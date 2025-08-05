"""Authentication schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr


class UserCreateSchema(BaseModel):
    """User creation schema."""
    email: EmailStr
    password: str


class UserLoginSchema(BaseModel):
    """User login schema."""
    email: EmailStr
    password: str


class TokenRefreshSchema(BaseModel):
    """Token refresh schema."""
    refresh_token: str


class UserResponseSchema(BaseModel):
    """User response schema."""
    id: UUID
    email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponseSchema(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AccessTokenResponseSchema(BaseModel):
    """Access token response schema."""
    access_token: str
    token_type: str = "bearer"