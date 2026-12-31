from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import require_permission
from app.core.config import settings
from app.core.permissions import Permission
from app.db import get_db
from app.models.client import Client
from app.models.lead import Lead
from app.models.project import Project, ProjectTask
from app.models.user import User
from app.schemas.projects import ProjectCreate, ProjectRead, ProjectUpdate, TaskCreate, TaskRead, TaskUpdate
from app.services.project_event_producer import enqueue_project_event
from app.services.workflow_events import emit_workflow_notification, project_recipient_ids

router = APIRouter(prefix="/projects", tags=["projects"])
MANAGER_ROLES = {"owner", "admin", "manager"}

@router.get("", response_model=list[ProjectRead])
async def list_projects(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_READ))],
    status_filter: str | None = Query(default=None, alias="status"),
    owner_id: UUID | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    query = select(Project)
    if status_filter:
        query = query.where(Project.status == status_filter)
    if owner_id:
        query = query.where(Project.owner_id == owner_id)
    if actor.role == "developer" and not actor.is_superuser:
        query = query.where(Project.owner_id == actor.id)
    result = await db.execute(query.order_by(Project.created_at.desc()).limit(limit).offset(offset))
    return list(result.scalars().all())

@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_WRITE))],
):
    if actor.role not in MANAGER_ROLES and not actor.is_superuser:
        raise HTTPException(status_code=403, detail="Only managers can create projects")
    client = await db.get(Client, payload.client_id)
    owner = await db.get(User, payload.owner_id)
    if client is None:
        raise HTTPException(status_code=422, detail="Client does not exist")
    if owner is None or not owner.is_active:
        raise HTTPException(status_code=422, detail="Project owner does not exist or is inactive")
    if payload.start_date and payload.due_date and payload.due_date < payload.start_date:
        raise HTTPException(status_code=422, detail="Due date cannot be before start date")
    if payload.lead_id is not None:
        lead = await db.get(Lead, payload.lead_id)
        if lead is None or lead.status != "won":
            raise HTTPException(status_code=422, detail="Project can only be created from a won lead")
        if lead.client_id not in (None, payload.client_id):
            raise HTTPException(status_code=409, detail="Lead is linked to a different client")
        lead.client_id = payload.client_id
    project = Project(**payload.model_dump())
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return project

@router.patch("/{project_id}", response_model=ProjectRead)
async def update_project(
    project_id: UUID,
    payload: ProjectUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_WRITE))],
):
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if actor.role not in MANAGER_ROLES and not actor.is_superuser:
        if project.owner_id != actor.id:
            raise HTTPException(status_code=403, detail="Project is not assigned to you")
        allowed = {"status"}
        if set(payload.model_dump(exclude_unset=True)) - allowed:
            raise HTTPException(status_code=403, detail="You may only update project status")
    changes = payload.model_dump(exclude_unset=True)
    if "owner_id" in changes and changes["owner_id"] is not None:
        owner = await db.get(User, changes["owner_id"])
        if owner is None or not owner.is_active:
            raise HTTPException(status_code=422, detail="Project owner does not exist or is inactive")
    start = changes.get("start_date", project.start_date)
    due = changes.get("due_date", project.due_date)
    if start and due and due < start:
        raise HTTPException(status_code=422, detail="Due date cannot be before start date")
    old_status = project.status
    old_owner_id = project.owner_id
    for key, value in changes.items():
        setattr(project, key, value)
    if project.status != old_status:
        recipients = await project_recipient_ids(db, project.owner_id, project.client_id)
        if settings.project_event_outbox_enabled:
            await enqueue_project_event(
                db, event_type="project.status_changed.v1", aggregate_type="project",
                aggregate_id=project.id, recipient_ids=recipients,
                payload={"project_name": project.name, "status": project.status},
            )
        else:
            await emit_workflow_notification(db, recipient_ids=recipients,
                event_key=f"project:{project.id}:status:{project.status}",
                event_type="project.status_changed", title="Loyiha holati yangilandi",
                message=f"{project.name}: yangi holat — {project.status}.")
    elif project.owner_id != old_owner_id:
        if settings.project_event_outbox_enabled:
            await enqueue_project_event(
                db, event_type="project.assigned.v1", aggregate_type="project",
                aggregate_id=project.id, recipient_ids=[project.owner_id],
                payload={"project_name": project.name, "owner_id": str(project.owner_id)},
            )
        else:
            await emit_workflow_notification(db, recipient_ids=[project.owner_id],
                event_key=f"project:{project.id}:owner:{project.owner_id}",
                event_type="project.assigned", title="Sizga loyiha biriktirildi",
                message=f"Sizga «{project.name}» loyihasi biriktirildi.")
    await db.commit()
    await db.refresh(project)
    return project

@router.get("/{project_id}/tasks", response_model=list[TaskRead])
async def list_tasks(
    project_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_READ))],
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if actor.role == "developer" and not actor.is_superuser and project.owner_id != actor.id:
        raise HTTPException(status_code=403, detail="Project is not assigned to you")
    result = await db.execute(select(ProjectTask).where(ProjectTask.project_id == project_id).order_by(ProjectTask.created_at).limit(limit).offset(offset))
    return list(result.scalars().all())

@router.post("/{project_id}/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    project_id: UUID,
    payload: TaskCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_WRITE))],
):
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if actor.role not in MANAGER_ROLES and not actor.is_superuser and project.owner_id != actor.id:
        raise HTTPException(status_code=403, detail="Project is not assigned to you")
    if payload.assignee_id is not None:
        assignee = await db.get(User, payload.assignee_id)
        if assignee is None or not assignee.is_active:
            raise HTTPException(status_code=422, detail="Assignee does not exist or is inactive")
    task = ProjectTask(project_id=project_id, **payload.model_dump())
    db.add(task)
    await db.flush()
    if task.assignee_id:
        if settings.project_event_outbox_enabled:
            await enqueue_project_event(
                db, event_type="task.created_assigned.v1", aggregate_type="task",
                aggregate_id=task.id, recipient_ids=[task.assignee_id],
                payload={"project_id": str(project.id), "task_title": task.title,
                         "assignee_id": str(task.assignee_id)},
            )
        else:
            await emit_workflow_notification(db, recipient_ids=[task.assignee_id],
                event_key=f"task:{task.id}:created",
                event_type="task.assigned", title="Yangi vazifa biriktirildi",
                message=f"«{task.title}» vazifasi sizga biriktirildi.")
    await db.commit()
    await db.refresh(task)
    return task

@router.patch("/{project_id}/tasks/{task_id}", response_model=TaskRead)
async def update_task(
    project_id: UUID,
    task_id: UUID,
    payload: TaskUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_WRITE))],
):
    project = await db.get(Project, project_id)
    task = await db.get(ProjectTask, task_id)
    if project is None or task is None or task.project_id != project_id:
        raise HTTPException(status_code=404, detail="Task not found")
    if actor.role not in MANAGER_ROLES and not actor.is_superuser and project.owner_id != actor.id and task.assignee_id != actor.id:
        raise HTTPException(status_code=403, detail="Task is not assigned to you")
    old_assignee_id = task.assignee_id
    changes = payload.model_dump(exclude_unset=True)
    if "assignee_id" in changes and changes["assignee_id"] is not None:
        assignee = await db.get(User, changes["assignee_id"])
        if assignee is None or not assignee.is_active:
            raise HTTPException(status_code=422, detail="Assignee does not exist or is inactive")
    for key, value in changes.items():
        setattr(task, key, value)
    if task.assignee_id and task.assignee_id != old_assignee_id:
        if settings.project_event_outbox_enabled:
            await enqueue_project_event(
                db, event_type="task.assigned.v1", aggregate_type="task",
                aggregate_id=task.id, recipient_ids=[task.assignee_id],
                payload={"project_id": str(project.id), "task_title": task.title,
                         "assignee_id": str(task.assignee_id)},
            )
        else:
            await emit_workflow_notification(db, recipient_ids=[task.assignee_id],
                event_key=f"task:{task.id}:assigned:{task.assignee_id}",
                event_type="task.assigned", title="Sizga vazifa biriktirildi",
                message=f"«{task.title}» vazifasi sizga biriktirildi.")
    await db.commit()
    await db.refresh(task)
    return task
