from datetime import date, datetime, timezone
from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_permission
from app.core.permissions import Permission
from app.db import get_db
from app.models.contracts import Contract, WorkOrder
from app.models.project import Project
from app.models.user import User
from app.services.workflow_events import emit_workflow_notification, project_recipient_ids
from app.schemas.contracts import (
    ContractCreate, ContractRead, ContractStatusUpdate,
    WorkOrderCreate, WorkOrderRead, WorkOrderStatusUpdate,
)

router = APIRouter(prefix="/delivery", tags=["contracts-and-delivery"])
MANAGERS = {"owner", "admin", "manager"}
CONTRACT_TRANSITIONS = {
    "draft": {"sent", "expired"},
    "sent": {"accepted", "rejected", "expired"},
}
ORDER_TRANSITIONS = {
    "requested": {"approved", "cancelled"},
    "approved": {"in_progress", "cancelled"},
    "in_progress": {"review", "cancelled"},
    "review": {"delivered", "in_progress"},
    "delivered": {"accepted", "rejected"},
    "rejected": {"in_progress", "cancelled"},
}

def require_manager(actor: User) -> None:
    if actor.role not in MANAGERS and not actor.is_superuser:
        raise HTTPException(status_code=403, detail="Manager permission required")

async def project_access(db: AsyncSession, project_id: UUID, actor: User) -> Project:
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if actor.role == "developer" and not actor.is_superuser and project.owner_id != actor.id:
        raise HTTPException(status_code=403, detail="Project is not assigned to you")
    return project

@router.post("/contracts", response_model=ContractRead, status_code=status.HTTP_201_CREATED)
async def create_contract(
    payload: ContractCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.FINANCE_WRITE))],
):
    require_manager(actor)
    project = await db.get(Project, payload.project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if payload.valid_until and payload.valid_until < date.today():
        raise HTTPException(status_code=422, detail="Contract validity date cannot be in the past")
    contract = Contract(
        project_id=project.id, client_id=project.client_id, number=payload.number,
        title=payload.title, body=payload.body, valid_until=payload.valid_until,
        created_by=actor.id,
    )
    db.add(contract)
    await db.flush()
    recipients = await project_recipient_ids(db, project.owner_id, project.client_id)
    await emit_workflow_notification(db, recipient_ids=recipients,
        event_key=f"contract:{contract.id}:created",
        event_type="contract.created", title="Yangi shartnoma tayyorlandi",
        message=f"«{contract.title}» shartnomasi yuborishga tayyor.")
    await db.commit()
    await db.refresh(contract)
    return contract

@router.get("/contracts", response_model=list[ContractRead])
async def list_contracts(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.FINANCE_READ))],
    project_id: UUID | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    query = select(Contract)
    if project_id:
        query = query.where(Contract.project_id == project_id)
    if status_filter:
        query = query.where(Contract.status == status_filter)
    if actor.role == "developer" and not actor.is_superuser:
        query = query.join(Project, Contract.project_id == Project.id).where(Project.owner_id == actor.id)
    result = await db.execute(query.order_by(Contract.created_at.desc()).limit(limit).offset(offset))
    return list(result.scalars().all())

@router.patch("/contracts/{contract_id}/status", response_model=ContractRead)
async def update_contract_status(
    contract_id: UUID,
    payload: ContractStatusUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.FINANCE_WRITE))],
):
    require_manager(actor)
    contract = await db.scalar(select(Contract).where(Contract.id == contract_id).with_for_update())
    if contract is None:
        raise HTTPException(status_code=404, detail="Contract not found")
    if payload.status not in CONTRACT_TRANSITIONS.get(contract.status, set()):
        raise HTTPException(status_code=409, detail=f"Transition from {contract.status} to {payload.status} is not allowed")
    if payload.status == "accepted":
        if contract.valid_until and contract.valid_until < date.today():
            raise HTTPException(status_code=409, detail="Expired contract cannot be accepted")
        if not payload.accepted_by_name or not payload.acceptance_reference:
            raise HTTPException(status_code=422, detail="Acceptance representative and evidence reference are required")
        contract.accepted_by_name = payload.accepted_by_name
        contract.acceptance_reference = payload.acceptance_reference
        contract.accepted_at = datetime.now(timezone.utc)
    contract.status = payload.status
    project = await db.get(Project, contract.project_id)
    recipients = await project_recipient_ids(db, project.owner_id, contract.client_id)
    await emit_workflow_notification(db, recipient_ids=recipients,
        event_key=f"contract:{contract.id}:status:{payload.status}",
        event_type="contract.status_changed", title="Shartnoma holati yangilandi",
        message=f"«{contract.title}» shartnomasi: {payload.status}.")
    await db.commit()
    await db.refresh(contract)
    return contract

@router.post("/projects/{project_id}/orders", response_model=WorkOrderRead, status_code=status.HTTP_201_CREATED)
async def create_work_order(
    project_id: UUID,
    payload: WorkOrderCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_WRITE))],
):
    require_manager(actor)
    project = await project_access(db, project_id, actor)
    if payload.due_date and project.due_date and payload.due_date > project.due_date:
        raise HTTPException(status_code=422, detail="Work order due date cannot exceed project due date")
    order = WorkOrder(project_id=project.id, number=payload.number, title=payload.title,
                      description=payload.description, due_date=payload.due_date, created_by=actor.id)
    db.add(order)
    await db.flush()
    recipients = await project_recipient_ids(db, project.owner_id, project.client_id)
    await emit_workflow_notification(db, recipient_ids=recipients,
        event_key=f"work-order:{order.id}:created",
        event_type="work_order.created", title="Yangi ish buyurtmasi",
        message=f"«{order.title}» ish buyurtmasi yaratildi.")
    await db.commit()
    await db.refresh(order)
    return order

@router.get("/projects/{project_id}/orders", response_model=list[WorkOrderRead])
async def list_work_orders(
    project_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_READ))],
):
    await project_access(db, project_id, actor)
    result = await db.execute(select(WorkOrder).where(WorkOrder.project_id == project_id).order_by(WorkOrder.created_at))
    return list(result.scalars().all())

@router.patch("/orders/{order_id}/status", response_model=WorkOrderRead)
async def update_work_order_status(
    order_id: UUID,
    payload: WorkOrderStatusUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_WRITE))],
):
    order = await db.scalar(select(WorkOrder).where(WorkOrder.id == order_id).with_for_update())
    if order is None:
        raise HTTPException(status_code=404, detail="Work order not found")
    project = await project_access(db, order.project_id, actor)
    if actor.role not in MANAGERS and not actor.is_superuser and project.owner_id != actor.id:
        raise HTTPException(status_code=403, detail="Only project managers may change work order status")
    if payload.status not in ORDER_TRANSITIONS.get(order.status, set()):
        raise HTTPException(status_code=409, detail=f"Transition from {order.status} to {payload.status} is not allowed")
    order.status = payload.status
    recipients = await project_recipient_ids(db, project.owner_id, project.client_id)
    await emit_workflow_notification(db, recipient_ids=recipients,
        event_key=f"work-order:{order.id}:status:{payload.status}",
        event_type="work_order.status_changed", title="Ish buyurtmasi yangilandi",
        message=f"«{order.title}» buyurtmasi: {payload.status}.")
    await db.commit()
    await db.refresh(order)
    return order
