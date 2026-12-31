from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_db
from app.models.lead import Lead
from app.schemas.lead import LeadCreate, LeadRead
router = APIRouter(prefix="/leads", tags=["leads"])
@router.post("", response_model=LeadRead, status_code=status.HTTP_201_CREATED)
async def create_lead(payload: LeadCreate, db: AsyncSession = Depends(get_db)) -> Lead:
    if not payload.consent:
        raise HTTPException(status_code=400, detail="Consent is required")
    lead = Lead(name=payload.name, contact=payload.contact, service=payload.service, brief=payload.brief, preferred_locale=payload.preferred_locale, source="website", status="new", consent_at=datetime.now(timezone.utc))
    try:
        db.add(lead)
        await db.commit()
        await db.refresh(lead)
    except SQLAlchemyError as exc:
        await db.rollback()
        raise HTTPException(status_code=503, detail="Lead service temporarily unavailable") from exc
    return lead
