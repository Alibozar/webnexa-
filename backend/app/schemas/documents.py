from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator
from typing import Annotated

SafeFilename = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]
class DocumentCreate(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    category: str = Field(default="general", pattern=r"^(general|contract|invoice|design|source|report)$")
class DocumentVersionIntentCreate(BaseModel):
    original_filename: SafeFilename
    declared_mime_type: str = Field(pattern=r"^(application/pdf|image/png|image/jpeg|image/webp|text/plain|application/zip)$")

    @field_validator("original_filename")
    @classmethod
    def validate_filename(cls, value: str) -> str:
        if "/" in value or "\\" in value or any(ord(char) < 32 for char in value):
            raise ValueError("Filename must not contain path separators or control characters")
        if value in {".", ".."}:
            raise ValueError("Invalid filename")
        return value
    declared_size_bytes: int = Field(gt=0, le=25 * 1024 * 1024)
    sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")
class DocumentVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    version_number: int
    original_filename: str
    declared_mime_type: str
    declared_size_bytes: int
    sha256: str
    storage_status: str
    created_at: datetime
class DocumentRead(BaseModel):
    id: UUID
    project_id: UUID
    title: str
    category: str
    created_at: datetime
    versions: list[DocumentVersionRead]
