import pytest
from pydantic import ValidationError
from app.schemas.projects import ProjectCreate, ProjectUpdate, TaskCreate, TaskUpdate

def test_project_name_must_not_be_blank():
    with pytest.raises(ValidationError):
        ProjectCreate(client_id="00000000-0000-0000-0000-000000000001", owner_id="00000000-0000-0000-0000-000000000002", name="  ")

def test_project_status_is_restricted():
    with pytest.raises(ValidationError):
        ProjectUpdate(status="queued")

def test_task_status_is_restricted():
    with pytest.raises(ValidationError):
        TaskUpdate(status="finished")

def test_task_title_must_not_be_blank():
    with pytest.raises(ValidationError):
        TaskCreate(title=" ")
