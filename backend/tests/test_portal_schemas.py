import pytest
from pydantic import ValidationError
from app.core.permissions import Permission, has_permission
from app.schemas.portal import ClientPortalUserCreate, PortalCommentCreate

def test_client_role_has_only_portal_permissions():
    assert has_permission("client", Permission.CLIENT_PORTAL_READ)
    assert has_permission("client", Permission.CLIENT_PORTAL_WRITE)
    assert not has_permission("client", Permission.FINANCE_READ)
    assert not has_permission("client", Permission.PROJECTS_READ)
    assert not has_permission("client", Permission.LEADS_READ)

def test_portal_user_requires_strong_password():
    with pytest.raises(ValidationError):
        ClientPortalUserCreate(
            client_id="00000000-0000-0000-0000-000000000001",
            username="client_user", email="client@example.com",
            full_name="Client User", password="short",
        )

def test_portal_user_rejects_invalid_email():
    with pytest.raises(ValidationError):
        ClientPortalUserCreate(
            client_id="00000000-0000-0000-0000-000000000001",
            username="client_user", email="invalid",
            full_name="Client User", password="a-strong-password-123",
        )

def test_portal_comment_rejects_blank_message():
    with pytest.raises(ValidationError):
        PortalCommentCreate(message="   ")
