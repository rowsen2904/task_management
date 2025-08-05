from typing import Dict, Tuple
from uuid import UUID

from app.domain.entities.user import User
from app.domain.exceptions import InvalidCredentialsException, UserAlreadyExistsException
from app.infrastructure.repositories.user_repository import UserRepository
from app.infrastructure.security.password_hasher import PasswordHasher
from app.infrastructure.security.token_manager import TokenManager


class AuthService:
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        token_manager: TokenManager
    ):
        self.user_repository = user_repository
        self.password_hasher = password_hasher
        self.token_manager = token_manager
    
    async def register_user(self, email: str, password: str) -> User:
        existing_user = await self.user_repository.get_by_email(email)
        if existing_user:
            raise UserAlreadyExistsException(f"User with email {email} already exists")
        
        hashed_password = self.password_hasher.hash_password(password)
        user = User(email=email, hashed_password=hashed_password)
        return await self.user_repository.save(user)
    
    async def authenticate_user(self, email: str, password: str) -> User:
        user = await self.user_repository.get_by_email(email)
        
        if not user:
            raise InvalidCredentialsException("Invalid email or password")
        
        if not user.is_active:
            raise InvalidCredentialsException("User account is deactivated")
        
        if not self.password_hasher.verify_password(password, user.hashed_password):
            raise InvalidCredentialsException("Invalid email or password")
        
        return user
    
    def create_tokens_for_user(self, user: User) -> Tuple[str, str]:
        token_data = {
            "user_id": str(user.id),
            "email": user.email
        }
        
        access_token = self.token_manager.create_access_token(token_data)
        refresh_token = self.token_manager.create_refresh_token(token_data)
        
        return access_token, refresh_token
    
    async def refresh_access_token(self, refresh_token: str) -> str:
        try:
            payload = self.token_manager.decode_token(refresh_token, token_type="refresh")
            email = payload.get("email")
            
            if not email:
                raise InvalidCredentialsException("Invalid refresh token")
            
            user = await self.user_repository.get_by_email(email)
            if not user or not user.is_active:
                raise InvalidCredentialsException("User not found or inactive")
            token_data = {
                "user_id": str(user.id),
                "email": user.email
            }
            
            return self.token_manager.create_access_token(token_data)
        
        except Exception:
            raise InvalidCredentialsException("Invalid refresh token")
    
    async def get_user_from_token(self, access_token: str) -> User:
        try:
            email = self.token_manager.extract_email_from_token(access_token)
            user = await self.user_repository.get_by_email(email)
            
            if not user or not user.is_active:
                raise InvalidCredentialsException("User not found or inactive")
            
            return user
        
        except Exception:
            raise InvalidCredentialsException("Invalid access token")