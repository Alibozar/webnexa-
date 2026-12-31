from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from typing import Annotated

PortalUsername = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=80, pattern=r"^[a-zA-Z0-9_.-]+$")]

class ClientPortalUserCreate(BaseModel):
    client_id: UUID
    username: PortalUsername
    email: str = Field(min_length=5, max_length=254)
    full_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=12, max_length=128)

class PortalCommentCreate(BaseModel):
    message: str = Field(min_length=1, max_length=5000)

class PortalCommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    project_id: UUID
    author_id: UUID
    message: str
    created_at: datetime

class PortalProjectRead(BaseModel):
    id: UUID
    name: str
    description: str | None
    status: str
    start_date: object | None
    due_date: object | None

class PortalOrderRead(BaseModel):
    id: UUID
    project_id: UUID
    number: str
    title: str
    description: str | None
    status: str
    due_date: object | None
