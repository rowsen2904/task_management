from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.user import User
from app.domain.exceptions import UserAlreadyExistsException, UserNotFoundException
from app.infrastructure.database.mappers import UserMapper
from app.infrastructure.database.models import UserModel
from app.infrastructure.repositories.base import BaseRepository


class UserRepository(BaseRepository[User, UserModel]):
    """User repository implementation."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(session)
    
    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by ID."""
        stmt = select(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        
        if model is None:
            return None
        
        return UserMapper.to_entity(model)
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        stmt = select(UserModel).where(UserModel.email == email)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        
        if model is None:
            return None
        
        return UserMapper.to_entity(model)
    
    async def get_all(self) -> List[User]:
        """Get all users."""
        stmt = select(UserModel)
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        
        return [UserMapper.to_entity(model) for model in models]
    
    async def save(self, user: User) -> User:
        """Save user."""
        try:
            # Check if user exists
            existing_model = await self.session.get(UserModel, user.id)
            
            if existing_model:
                # Update existing user
                UserMapper.update_model_from_entity(existing_model, user)
                await self.session.commit()
                await self.session.refresh(existing_model)
                return UserMapper.to_entity(existing_model)
            else:
                # Create new user
                model = UserMapper.to_model(user)
                self.session.add(model)
                await self.session.commit()
                await self.session.refresh(model)
                return UserMapper.to_entity(model)
        
        except IntegrityError as e:
            await self.session.rollback()
            if "email" in str(e.orig):
                raise UserAlreadyExistsException(f"User with email {user.email} already exists")
            raise
    
    async def delete(self, user_id: UUID) -> None:
        """Delete user by ID."""
        model = await self.session.get(UserModel, user_id)
        if model is None:
            raise UserNotFoundException(f"User with ID {user_id} not found")
        
        await self.session.delete(model)
        await self.session.commit()
    
    async def exists_by_email(self, email: str) -> bool:
        """Check if user exists by email."""
        stmt = select(UserModel.id).where(UserModel.email == email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None