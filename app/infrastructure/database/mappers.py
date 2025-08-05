from typing import Optional

from app.domain.entities.task import Task
from app.domain.entities.user import User
from app.infrastructure.database.models import TaskModel, UserModel


class UserMapper:
    """User entity to model mapper."""
    
    @staticmethod
    def to_entity(model: UserModel) -> User:
        """Convert UserModel to User entity."""
        return User(
            user_id=model.id,
            email=model.email,
            hashed_password=model.hashed_password,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
    
    @staticmethod
    def to_model(entity: User) -> UserModel:
        """Convert User entity to UserModel."""
        return UserModel(
            id=entity.id,
            email=entity.email,
            hashed_password=entity.hashed_password,
            is_active=entity.is_active,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )
    
    @staticmethod
    def update_model_from_entity(model: UserModel, entity: User) -> None:
        """Update model fields from entity."""
        model.email = entity.email
        model.hashed_password = entity.hashed_password
        model.is_active = entity.is_active
        model.updated_at = entity.updated_at


class TaskMapper:
    """Task entity to model mapper."""
    
    @staticmethod
    def to_entity(model: TaskModel) -> Task:
        """Convert TaskModel to Task entity."""
        return Task(
            task_id=model.id,
            title=model.title,
            description=model.description,
            status=model.status,
            priority=model.priority,
            owner_id=model.owner_id,
            due_date=model.due_date,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
    
    @staticmethod
    def to_model(entity: Task) -> TaskModel:
        """Convert Task entity to TaskModel."""
        return TaskModel(
            id=entity.id,
            title=entity.title,
            description=entity.description,
            status=entity.status,
            priority=entity.priority,
            owner_id=entity.owner_id,
            due_date=entity.due_date,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )
    
    @staticmethod
    def update_model_from_entity(model: TaskModel, entity: Task) -> None:
        """Update model fields from entity."""
        model.title = entity.title
        model.description = entity.description
        model.status = entity.status
        model.priority = entity.priority
        model.due_date = entity.due_date
        model.updated_at = entity.updated_at