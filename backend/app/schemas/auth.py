from uuid import UUID
from typing import Annotated
from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints
Username=Annotated[str,StringConstraints(strip_whitespace=True,min_length=3,max_length=80,pattern=r"^[a-zA-Z0-9_.-]+$")]
FullName=Annotated[str,StringConstraints(strip_whitespace=True,min_length=2,max_length=160)]
class UserCreate(BaseModel):
    username: Username
    email: EmailStr
    full_name: FullName
    password: str=Field(min_length=12,max_length=128)
    role: str=Field(pattern="^(admin|manager|sales|developer|accountant)$")
class UserRead(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id: UUID
    username: str
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
class TokenResponse(BaseModel):
    access_token: str
    token_type: str="bearer"
    expires_in: int
