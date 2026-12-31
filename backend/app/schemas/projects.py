from datetime import date, datetime
from uuid import UUID
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

ProjectName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=180)]
TaskTitle = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=180)]

class ProjectCreate(BaseModel):
    client_id: UUID
    lead_id: UUID | None = None
    name: ProjectName
    description: str | None = Field(default=None, max_length=10000)
    owner_id: UUID
    start_date: date | None = None
    due_date: date | None = None

class ProjectUpdate(BaseModel):
    name: ProjectName | None = None
    description: str | None = Field(default=None, max_length=10000)
    status: str | None = Field(default=None, pattern="^(planned|active|on_hold|completed|cancelled)$")
    owner_id: UUID | None = None
    start_date: date | None = None
    due_date: date | None = None

class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    client_id: UUID
    lead_id: UUID | None
    name: str
    description: str | None
    status: str
    owner_id: UUID
    start_date: date | None
    due_date: date | None
    created_at: datetime

class TaskCreate(BaseModel):
    title: TaskTitle
    description: str | None = Field(default=None, max_length=5000)
    assignee_id: UUID | None = None
    due_date: date | None = None

class TaskUpdate(BaseModel):
    title: TaskTitle | None = None
    description: str | None = Field(default=None, max_length=5000)
    status: str | None = Field(default=None, pattern="^(todo|in_progress|blocked|done|cancelled)$")
    assignee_id: UUID | None = None
    due_date: date | None = None

class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    project_id: UUID
    title: str
    description: str | None
    status: str
    assignee_id: UUID | None
    due_date: date | None
    created_at: datetime
