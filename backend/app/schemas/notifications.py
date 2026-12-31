from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class NotificationCreate(BaseModel):
    recipient_id: UUID
    event_type: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9_.-]+$")
    title: str = Field(min_length=2, max_length=180)
    message: str = Field(min_length=1, max_length=4000)
    channel: str = Field(default="in_app", pattern=r"^in_app$")

class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    event_type: str
    title: str
    message: str
    status: str
    is_read: bool
    created_at: datetime
    read_at: datetime | None
