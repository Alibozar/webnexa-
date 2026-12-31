from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import require_permission
from app.core.permissions import Permission
from app.db import get_db
from app.models.activity import CRMActivity
from app.models.client import Client
from app.models.lead import Lead
from app.models.user import User
from app.schemas.crm import ActivityCreate, ActivityRead, ClientCreate, ClientRead, CRMDashboard, LeadCRMRead, LeadUpdate

router = APIRouter(prefix="/crm", tags=["CRM"])
VALID_STATUSES = {"new", "contacted", "qualified", "proposal", "won", "lost"}

@router.get("/leads", response_model=list[LeadCRMRead])
async def list_leads(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.LEADS_READ))],
    status_filter: str | None = Query(default=None, alias="status"),
    assigned_to: UUID | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    query = select(Lead)
    if status_filter:
        if status_filter not in VALID_STATUSES:
            raise HTTPException(status_code=422, detail="Invalid lead status")
        query = query.where(Lead.status == status_filter)
    if assigned_to:
        query = query.where(Lead.assigned_to == assigned_to)
    if actor.role == "sales" and not actor.is_superuser:
        query = query.where(Lead.assigned_to == actor.id)
    result = await db.execute(query.order_by(Lead.created_at.desc()).limit(limit).offset(offset))
    return list(result.scalars().all())

@router.patch("/leads/{lead_id}", response_model=LeadCRMRead)
async def update_lead(
    lead_id: UUID,
    payload: LeadUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.LEADS_WRITE))],
):
    lead = await db.get(Lead, lead_id)
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    if actor.role == "sales" and not actor.is_superuser and lead.assigned_to not in (None, actor.id):
        raise HTTPException(status_code=403, detail="Lead is assigned to another team member")
    changes = payload.model_dump(exclude_unset=True)
    if "assigned_to" in changes and changes["assigned_to"] is not None:
        assignee = await db.get(User, changes["assigned_to"])
        if assignee is None or not assignee.is_active:
            raise HTTPException(status_code=422, detail="Assignee does not exist or is inactive")
        if actor.role == "sales" and not actor.is_superuser:
            raise HTTPException(status_code=403, detail="Only managers can assign leads")
    if "client_id" in changes and changes["client_id"] is not None and await db.get(Client, changes["client_id"]) is None:
        raise HTTPException(status_code=422, detail="Client does not exist")
    for key, value in changes.items():
        setattr(lead, key, value)
    await db.commit()
    await db.refresh(lead)
    return lead

@router.get("/clients", response_model=list[ClientRead])
async def list_clients(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.LEADS_READ))],
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    result = await db.execute(select(Client).order_by(Client.created_at.desc()).limit(limit).offset(offset))
    return list(result.scalars().all())

@router.post("/clients", response_model=ClientRead, status_code=status.HTTP_201_CREATED)
async def create_client(
    payload: ClientCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.LEADS_WRITE))],
):
    client = Client(**payload.model_dump())
    db.add(client)
    await db.commit()
    await db.refresh(client)
    return client

@router.post("/activities", response_model=ActivityRead, status_code=status.HTTP_201_CREATED)
async def create_activity(
    payload: ActivityCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.LEADS_WRITE))],
):
    if payload.lead_id is None and payload.client_id is None:
        raise HTTPException(status_code=422, detail="An activity must reference a lead or client")
    if payload.lead_id is not None:
        lead = await db.get(Lead, payload.lead_id)
        if lead is None:
            raise HTTPException(status_code=404, detail="Lead not found")
        if actor.role == "sales" and not actor.is_superuser and lead.assigned_to not in (None, actor.id):
            raise HTTPException(status_code=403, detail="Lead is assigned to another team member")
    if payload.client_id is not None and await db.get(Client, payload.client_id) is None:
        raise HTTPException(status_code=404, detail="Client not found")
    activity = CRMActivity(**payload.model_dump(), actor_id=actor.id)
    db.add(activity)
    await db.commit()
    await db.refresh(activity)
    return activity

@router.get("/activities", response_model=list[ActivityRead])
async def list_activities(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.LEADS_READ))],
    lead_id: UUID | None = None,
    client_id: UUID | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    if (lead_id is None) == (client_id is None):
        raise HTTPException(status_code=422, detail="Provide exactly one of lead_id or client_id")
    query = select(CRMActivity)
    if lead_id is not None:
        query = query.where(CRMActivity.lead_id == lead_id)
        if actor.role == "sales" and not actor.is_superuser:
            lead = await db.get(Lead, lead_id)
            if lead is None:
                raise HTTPException(status_code=404, detail="Lead not found")
            if lead.assigned_to != actor.id:
                raise HTTPException(status_code=403, detail="Lead is not assigned to you")
    if client_id is not None:
        if actor.role == "sales" and not actor.is_superuser:
            raise HTTPException(status_code=403, detail="Client activity access requires manager permissions")
        query = query.where(CRMActivity.client_id == client_id)
    result = await db.execute(query.order_by(CRMActivity.created_at.desc()).limit(limit).offset(offset))
    return list(result.scalars().all())

@router.get("/dashboard", response_model=CRMDashboard)
async def dashboard(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.LEADS_READ))],
):
    lead_query = select(Lead)
    if actor.role == "sales" and not actor.is_superuser:
        lead_query = lead_query.where(Lead.assigned_to == actor.id)
    counts = {}
    for key in ("new", "won", "lost"):
        counts[key] = await db.scalar(select(func.count()).select_from(lead_query.where(Lead.status == key).subquery())) or 0
    total = await db.scalar(select(func.count()).select_from(lead_query.subquery())) or 0
    active = await db.scalar(select(func.count()).select_from(lead_query.where(Lead.status.in_({"contacted", "qualified", "proposal"})).subquery())) or 0
    clients = await db.scalar(select(func.count()).select_from(Client)) or 0
    return CRMDashboard(total_leads=total, new_leads=counts["new"], active_leads=active, won_leads=counts["won"], lost_leads=counts["lost"], total_clients=clients)
