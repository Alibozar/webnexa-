from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import require_permission
from app.core.permissions import Permission
from app.db import get_db
from app.models.documents import ProjectDocument, DocumentVersion, DocumentAuditEvent
from app.models.project import Project
from app.models.user import User
from app.schemas.documents import DocumentCreate, DocumentVersionIntentCreate, DocumentVersionRead

router = APIRouter(prefix="/documents", tags=["documents"])

async def _project(db: AsyncSession, project_id: UUID, actor: User) -> Project:
    obj = await db.get(Project, project_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if actor.role == "developer" and not actor.is_superuser and obj.owner_id != actor.id:
        # Return 404 to avoid disclosing another team's project identifiers.
        raise HTTPException(status_code=404, detail="Project not found")
    return obj

async def _client_project(db: AsyncSession, project_id: UUID, actor: User) -> Project:
    if actor.role != "client" or actor.client_id is None:
        raise HTTPException(status_code=403, detail="Client portal account is not linked")
    obj = await db.scalar(select(Project).where(Project.id == project_id, Project.client_id == actor.client_id))
    if obj is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return obj

@router.post("/projects/{project_id}", status_code=status.HTTP_201_CREATED)
async def create_document(project_id: UUID, payload: DocumentCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_WRITE))]):
    await _project(db, project_id, actor)
    doc = ProjectDocument(project_id=project_id, title=payload.title.strip(), category=payload.category, created_by=actor.id)
    db.add(doc)
    await db.flush()
    db.add(DocumentAuditEvent(document_id=doc.id, actor_id=actor.id, action="document_created"))
    await db.commit()
    await db.refresh(doc)
    return {"id": str(doc.id), "project_id": str(doc.project_id), "title": doc.title, "category": doc.category, "created_at": doc.created_at.isoformat()}

@router.post("/{document_id}/versions", response_model=DocumentVersionRead, status_code=status.HTTP_201_CREATED)
async def create_version_intent(document_id: UUID, payload: DocumentVersionIntentCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.PROJECTS_WRITE))]):
    doc = await db.get(ProjectDocument, document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    # A developer may add versions only to documents in their own projects.
    await _project(db, doc.project_id, actor)
    latest = await db.scalar(select(func.max(DocumentVersion.version_number)).where(DocumentVersion.document_id == document_id))
    version = DocumentVersion(document_id=document_id, version_number=(latest or 0) + 1,
        original_filename=payload.original_filename, declared_mime_type=payload.declared_mime_type,
        declared_size_bytes=payload.declared_size_bytes, sha256=payload.sha256.lower(),
        storage_status="awaiting_storage", created_by=actor.id)
    db.add(version)
    await db.flush()
    db.add(DocumentAuditEvent(document_id=document_id, version_id=version.id, actor_id=actor.id, action="version_intent_created"))
    await db.commit()
    await db.refresh(version)
    return version

@router.get("/projects/{project_id}")
async def client_project_documents(project_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.CLIENT_PORTAL_READ))]):
    await _client_project(db, project_id, actor)
    result = await db.execute(select(ProjectDocument).where(ProjectDocument.project_id == project_id).order_by(ProjectDocument.created_at.desc()))
    documents = list(result.scalars().all())
    response = []
    for doc in documents:
        versions_result = await db.execute(select(DocumentVersion).where(
            DocumentVersion.document_id == doc.id, DocumentVersion.storage_status == "available"
        ).order_by(DocumentVersion.version_number.desc()))
        versions = list(versions_result.scalars().all())
        if versions:
            response.append({"id": doc.id, "project_id": doc.project_id, "title": doc.title,
                "category": doc.category, "created_at": doc.created_at, "versions": versions})
    return response
