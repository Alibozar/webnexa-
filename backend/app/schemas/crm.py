from datetime import datetime
from uuid import UUID
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=160)]

class ClientCreate(BaseModel):
    name: ShortText
    company: str | None = Field(default=None, max_length=180)
    email: str | None = Field(default=None, max_length=254)
    phone: str | None = Field(default=None, max_length=40)
    notes: str | None = Field(default=None, max_length=5000)

class ClientRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    company: str | None
    email: str | None
    phone: str | None
    notes: str | None
    created_at: datetime

class LeadUpdate(BaseModel):
    status: str | None = Field(default=None, pattern="^(new|contacted|qualified|proposal|won|lost)$")
    assigned_to: UUID | None = None
    client_id: UUID | None = None
    service: str | None = Field(default=None, max_length=100)
    brief: str | None = Field(default=None, max_length=5000)

class LeadCRMRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    contact: str
    service: str | None
    brief: str | None
    preferred_locale: str
    source: str
    status: str
    assigned_to: UUID | None
    client_id: UUID | None
    created_at: datetime

class ActivityCreate(BaseModel):
    lead_id: UUID | None = None
    client_id: UUID | None = None
    activity_type: str = Field(default="note", pattern="^(note|call|email|meeting|status_change)$")
    description: str = Field(min_length=2, max_length=5000)

class ActivityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    lead_id: UUID | None
    client_id: UUID | None
    actor_id: UUID
    activity_type: str
    description: str
    created_at: datetime

class CRMDashboard(BaseModel):
    total_leads: int
    new_leads: int
    active_leads: int
    won_leads: int
    lost_leads: int
    total_clients: int
