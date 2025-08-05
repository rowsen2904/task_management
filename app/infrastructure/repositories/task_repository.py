from typing import List, Optional
from uuid import UUID

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.entities.task import Task, TaskPriority, TaskStatus
from app.domain.exceptions import TaskNotFoundException
from app.infrastructure.database.mappers import TaskMapper
from app.infrastructure.database.models import TaskModel
from app.infrastructure.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task, TaskModel]):
    """Task repository implementation."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(session)
    
    async def get_by_id(self, task_id: UUID) -> Optional[Task]:
        """Get task by ID."""
        stmt = select(TaskModel).where(TaskModel.id == task_id)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        
        if model is None:
            return None
        
        return TaskMapper.to_entity(model)
    
    async def get_by_id_and_owner(self, task_id: UUID, owner_id: UUID) -> Optional[Task]:
        """Get task by ID and owner."""
        stmt = select(TaskModel).where(
            and_(TaskModel.id == task_id, TaskModel.owner_id == owner_id)
        )
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        
        if model is None:
            return None
        
        return TaskMapper.to_entity(model)
    
    async def get_all(self) -> List[Task]:
        """Get all tasks."""
        stmt = select(TaskModel)
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        
        return [TaskMapper.to_entity(model) for model in models]
    
    async def get_all_by_owner(
        self,
        owner_id: UUID,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        order_by: Optional[str] = None
    ) -> List[Task]:
        """Get all tasks for a specific owner with optional filtering."""
        stmt = select(TaskModel).where(TaskModel.owner_id == owner_id)
        
        # Apply filters
        if status is not None:
            stmt = stmt.where(TaskModel.status == status)
        
        if priority is not None:
            stmt = stmt.where(TaskModel.priority == priority)
        
        # Apply ordering
        if order_by:
            if order_by == "priority":
                stmt = stmt.order_by(TaskModel.priority.desc())
            elif order_by == "created_at":
                stmt = stmt.order_by(TaskModel.created_at.desc())
            elif order_by == "updated_at":
                stmt = stmt.order_by(TaskModel.updated_at.desc())
            elif order_by == "due_date":
                stmt = stmt.order_by(TaskModel.due_date.asc())
            elif order_by == "title":
                stmt = stmt.order_by(TaskModel.title.asc())
        else:
            # Default ordering by creation date
            stmt = stmt.order_by(TaskModel.created_at.desc())
        
        # Apply pagination
        if offset is not None:
            stmt = stmt.offset(offset)
        
        if limit is not None:
            stmt = stmt.limit(limit)
        
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        
        return [TaskMapper.to_entity(model) for model in models]
    
    async def save(self, task: Task) -> Task:
        """Save task."""
        # Check if task exists
        existing_model = await self.session.get(TaskModel, task.id)
        
        if existing_model:
            # Update existing task
            TaskMapper.update_model_from_entity(existing_model, task)
            await self.session.commit()
            await self.session.refresh(existing_model)
            return TaskMapper.to_entity(existing_model)
        else:
            # Create new task
            model = TaskMapper.to_model(task)
            self.session.add(model)
            await self.session.commit()
            await self.session.refresh(model)
            return TaskMapper.to_entity(model)
    
    async def delete(self, task_id: UUID) -> None:
        """Delete task by ID."""
        model = await self.session.get(TaskModel, task_id)
        if model is None:
            raise TaskNotFoundException(f"Task with ID {task_id} not found")
        
        await self.session.delete(model)
        await self.session.commit()
    
    async def count_by_owner(self, owner_id: UUID, status: Optional[TaskStatus] = None) -> int:
        """Count tasks by owner."""
        stmt = select(TaskModel).where(TaskModel.owner_id == owner_id)
        
        if status is not None:
            stmt = stmt.where(TaskModel.status == status)
        
        result = await self.session.execute(stmt)
        return len(result.scalars().all())