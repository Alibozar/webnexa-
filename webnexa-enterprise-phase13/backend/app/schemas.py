import re
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

class LeadCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=2, max_length=120)
    contact: str = Field(min_length=5, max_length=254)
    message: str = Field(min_length=10, max_length=5000)
    language: Literal["UZ", "RU", "EN"] = "UZ"
    website: str = Field(default="", max_length=200)

    @field_validator("contact")
    @classmethod
    def validate_contact(cls, value: str) -> str:
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+|\+?[0-9()\-\s]{7,25}", value):
            raise ValueError("Enter a valid email address or phone number")
        return value

class LeadCreated(BaseModel):
    id: int
    status: str
    message: str
