from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.api.deps import require_permission
from app.core.permissions import Permission
from app.core.security import hash_password
from app.db import get_db
from app.models.client import Client
from app.models.contracts import Contract, WorkOrder
from app.models.portal import PortalComment
from app.models.project import Project
from app.models.user import User
from app.schemas.portal import ClientPortalUserCreate, PortalCommentCreate, PortalCommentRead, PortalOrderRead, PortalProjectRead

router = APIRouter(prefix="/portal", tags=["client-portal"])

def _client_scope(actor: User) -> UUID:
    if actor.role != "client" or actor.client_id is None:
        raise HTTPException(status_code=403, detail="Client portal account is not linked to a client")
    return actor.client_id

async def _owned_project(db: AsyncSession, project_id: UUID, client_id: UUID) -> Project:
    project = await db.scalar(select(Project).where(Project.id == project_id, Project.client_id == client_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.post("/users", status_code=status.HTTP_201_CREATED)
async def create_portal_user(
    payload: ClientPortalUserCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.USERS_WRITE))],
):
    if actor.role not in {"owner", "admin"} and not actor.is_superuser:
        raise HTTPException(status_code=403, detail="Only owner or admin may create portal accounts")
    if await db.get(Client, payload.client_id) is None:
        raise HTTPException(status_code=404, detail="Client not found")
    email = payload.email.strip().lower()
    existing = await db.scalar(select(User).where(or_(User.username == payload.username, User.email == email)))
    if existing:
        raise HTTPException(status_code=409, detail="Username or email already exists")
    hashed = await run_in_threadpool(hash_password, payload.password)
    user = User(username=payload.username, email=email, full_name=payload.full_name.strip(),
                hashed_password=hashed, role="client", client_id=payload.client_id, is_active=True)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return {"id": str(user.id), "username": user.username, "client_id": str(user.client_id), "role": user.role}

@router.get("/me/projects", response_model=list[PortalProjectRead])
async def my_projects(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.CLIENT_PORTAL_READ))],
):
    client_id = _client_scope(actor)
    result = await db.execute(select(Project).where(Project.client_id == client_id).order_by(Project.created_at.desc()))
    return list(result.scalars().all())

@router.get("/projects/{project_id}/orders", response_model=list[PortalOrderRead])
async def project_orders(
    project_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.CLIENT_PORTAL_READ))],
):
    await _owned_project(db, project_id, _client_scope(actor))
    result = await db.execute(select(WorkOrder).where(WorkOrder.project_id == project_id).order_by(WorkOrder.created_at))
    return list(result.scalars().all())

@router.get("/projects/{project_id}/contracts")
async def project_contracts(
    project_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.CLIENT_PORTAL_READ))],
):
    await _owned_project(db, project_id, _client_scope(actor))
    result = await db.execute(select(Contract).where(Contract.project_id == project_id, Contract.status.in_({"sent", "accepted"})).order_by(Contract.created_at.desc()))
    return list(result.scalars().all())

@router.get("/projects/{project_id}/comments", response_model=list[PortalCommentRead])
async def list_comments(
    project_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.CLIENT_PORTAL_READ))],
):
    await _owned_project(db, project_id, _client_scope(actor))
    result = await db.execute(select(PortalComment).where(PortalComment.project_id == project_id).order_by(PortalComment.created_at))
    return list(result.scalars().all())

@router.post("/projects/{project_id}/comments", response_model=PortalCommentRead, status_code=status.HTTP_201_CREATED)
async def create_comment(
    project_id: UUID,
    payload: PortalCommentCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.CLIENT_PORTAL_WRITE))],
):
    await _owned_project(db, project_id, _client_scope(actor))
    comment = PortalComment(project_id=project_id, author_id=actor.id, message=payload.message.strip())
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return comment
