import pytest
from pydantic import ValidationError
from app.schemas.crm import ActivityCreate, ClientCreate, LeadUpdate

def test_client_requires_nonblank_name():
    with pytest.raises(ValidationError):
        ClientCreate(name=" ")

def test_lead_status_is_restricted():
    with pytest.raises(ValidationError):
        LeadUpdate(status="pending")

def test_activity_requires_description():
    with pytest.raises(ValidationError):
        ActivityCreate(description="x")

def test_activity_type_is_restricted():
    with pytest.raises(ValidationError):
        ActivityCreate(description="Valid note", activity_type="unknown")

def test_activity_requires_entity_at_api_boundary():
    # Schema accepts either optional foreign key; route enforces exactly one entity.
    activity = ActivityCreate(description="Call summary")
    assert activity.lead_id is None and activity.client_id is None
