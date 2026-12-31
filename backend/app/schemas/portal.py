from datetime import date, datetime
from uuid import UUID
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

PortalUsername = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=80, pattern=r"^[a-zA-Z0-9_.-]+$")]
PortalCommentMessage = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=5000)]


class ClientPortalUserCreate(BaseModel):
    client_id: UUID
    username: PortalUsername
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=12, max_length=128)


class PortalCommentCreate(BaseModel):
    message: PortalCommentMessage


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
    start_date: date | None
    due_date: date | None


class PortalOrderRead(BaseModel):
    id: UUID
    project_id: UUID
    number: str
    title: str
    description: str | None
    status: str
    due_date: date | None
