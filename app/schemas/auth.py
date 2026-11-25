from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr

from app.models import Role


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # build it straight from the DB model

    id: UUID
    email: EmailStr
    full_name: str
    role: Role


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut