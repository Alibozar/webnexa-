from fastapi import Request
from sqlalchemy.orm import Session
from .models import AuditLog


def record_audit(db: Session, request: Request, actor: dict, action: str,
                 resource_type: str, resource_id: str = "") -> None:
    # Store only action metadata; never record passwords, tokens, or submitted lead message content.
    ip = request.client.host if request.client else ""
    db.add(AuditLog(actor_email=actor["email"], actor_role=actor["role"],
                    action=action, resource_type=resource_type,
                    resource_id=str(resource_id), ip_address=ip))
