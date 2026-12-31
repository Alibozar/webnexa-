from datetime import date, datetime
from uuid import UUID
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

ContractTitle = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=180)]
OrderTitle = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=180)]

class ContractCreate(BaseModel):
    project_id: UUID
    number: str = Field(min_length=3, max_length=48)
    title: ContractTitle
    body: str = Field(min_length=20, max_length=50000)
    valid_until: date | None = None

class ContractStatusUpdate(BaseModel):
    status: str = Field(pattern="^(sent|accepted|rejected|expired)$")
    accepted_by_name: str | None = Field(default=None, min_length=2, max_length=160)
    acceptance_reference: str | None = Field(default=None, max_length=240)

class ContractRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    project_id: UUID
    client_id: UUID
    number: str
    title: str
    body: str
    status: str
    valid_until: date | None
    accepted_by_name: str | None
    acceptance_reference: str | None
    accepted_at: datetime | None
    created_at: datetime

class WorkOrderCreate(BaseModel):
    number: str = Field(min_length=3, max_length=48)
    title: OrderTitle
    description: str | None = Field(default=None, max_length=10000)
    due_date: date | None = None

class WorkOrderStatusUpdate(BaseModel):
    status: str = Field(pattern="^(approved|in_progress|review|delivered|accepted|rejected|cancelled)$")

class WorkOrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    project_id: UUID
    number: str
    title: str
    description: str | None
    status: str
    due_date: date | None
    created_by: UUID
    created_at: datetime
    updated_at: datetime
