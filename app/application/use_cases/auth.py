from typing import Dict, Tuple

from pydantic import BaseModel, EmailStr

from app.application.services.auth_service import AuthService
from app.domain.entities.user import User
from app.infrastructure.repositories.user_repository import UserRepository


class RegisterUserRequest(BaseModel):
    """Register user request."""
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    """Login request."""
    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    """Refresh token request."""
    refresh_token: str


class AuthUseCases:
    """Authentication use cases."""

    def __init__(
        self,
        auth_service: AuthService,
        user_repository: UserRepository
    ):
        self.auth_service = auth_service
        self.user_repository = user_repository

    async def register_user(self, request: RegisterUserRequest) -> Tuple[User, Tuple[str, str]]:
        """Register a new user and return tokens."""
        user = await self.auth_service.register_user(
            email=request.email,
            password=request.password
        )

        tokens = self.auth_service.create_tokens_for_user(user)

        return user, tokens

    async def login_user(self, request: LoginRequest) -> Tuple[User, Tuple[str, str]]:
        """Login user and return tokens."""
        user = await self.auth_service.authenticate_user(
            email=request.email,
            password=request.password
        )

        tokens = self.auth_service.create_tokens_for_user(user)

        return user, tokens

    async def refresh_token(self, request: RefreshTokenRequest) -> str:
        """Refresh access token."""
        return await self.auth_service.refresh_access_token(request.refresh_token)

    async def get_current_user(self, access_token: str) -> User:
        """Get current user from access token."""
        return await self.auth_service.get_user_from_token(access_token)
