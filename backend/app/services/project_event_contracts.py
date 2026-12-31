"""Versioned internal contract shared by project event producers and consumers."""
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProjectEventEnvelopeV1(BaseModel):
    """Stable v1 payload exchanged through the transactional outbox."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal[1]
    @field_validator("schema_version", mode="before")
    @classmethod
    def reject_boolean_schema_version(cls, value: object) -> object:
        if type(value) is not int:
            raise ValueError("schema_version must be an integer")
        return value

    producer: Literal["project-service"]
    aggregate_id: UUID
    recipient_ids: list[UUID] = Field(min_length=1)
    data: dict[str, Any]

    def unique_recipients(self) -> list[UUID]:
        """Return recipients in first-seen order without duplicates."""
        return list(dict.fromkeys(self.recipient_ids))
