from typing import Annotated
from pydantic import BaseModel, ConfigDict, StringConstraints

VerificationToken = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
]


class EmailVerificationConfirm(BaseModel):
    model_config = ConfigDict(extra="forbid")
    token: VerificationToken
