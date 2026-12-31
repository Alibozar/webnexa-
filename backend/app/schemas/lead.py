from datetime import datetime
from uuid import UUID
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
Contact = Annotated[str, StringConstraints(strip_whitespace=True, min_length=5, max_length=180)]
class LeadCreate(BaseModel):
    name: Name
    contact: Contact
    service: str | None = Field(default=None, max_length=100)
    brief: str | None = Field(default=None, max_length=5000)
    preferred_locale: str = Field(default="uz", pattern="^(uz|ru|en)$")
    consent: bool = Field(description="Explicit consent to be contacted about this enquiry")
class LeadRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    contact: str
    service: str | None
    preferred_locale: str
    status: str
    created_at: datetime
