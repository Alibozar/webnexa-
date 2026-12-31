from app.models.lead import Lead
from app.models.user import User
from app.models.client import Client
from app.models.activity import CRMActivity
from app.models.project import Project, ProjectTask
from app.models.billing import Quote, QuoteItem, Invoice, Payment
from app.models.contracts import Contract, WorkOrder
from app.models.portal import PortalComment
from app.models.documents import ProjectDocument, DocumentVersion, DocumentAuditEvent
from app.models.notifications import Notification
from app.models.notification_preferences import NotificationPreference
from app.models.notification_verification import NotificationVerificationChallenge

__all__ = [
    "Lead", "User", "Client", "CRMActivity", "Project", "ProjectTask",
    "Quote", "QuoteItem", "Invoice", "Payment", "Contract", "WorkOrder",
    "PortalComment", "ProjectDocument", "DocumentVersion", "DocumentAuditEvent",
    "Notification", "NotificationPreference", "NotificationVerificationChallenge",
]
