from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class NotificationCreate(BaseModel):
    recipient_id: UUID
    event_type: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9_.-]+$")
    title: str = Field(min_length=2, max_length=180)
    message: str = Field(min_length=1, max_length=4000)
    event_key: str | None = Field(default=None, min_length=1, max_length=180, pattern=r"^\\S(?:.*\\S)?$")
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

class NotificationPreferenceUpdate(BaseModel):
    in_app_enabled: bool | None = None
    email_opt_in: bool | None = None
    telegram_opt_in: bool | None = None
    locale: str | None = Field(default=None, pattern=r"^(uz|ru|en)$")

class NotificationPreferenceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    in_app_enabled: bool
    email_opt_in: bool
    telegram_opt_in: bool
    locale: str
    email_consent_at: datetime | None
    telegram_consent_at: datetime | None
    updated_at: datetime
