from datetime import datetime
from typing import List, Optional
from uuid import UUID

from app.domain.entities.task import Task, TaskPriority, TaskStatus
from app.domain.entities.user import User
from app.domain.exceptions import TaskNotFoundException, UnauthorizedTaskAccessException
from app.infrastructure.repositories.task_repository import TaskRepository


class TaskService:
    def __init__(self, task_repository: TaskRepository):
        self.task_repository = task_repository
    
    async def create_task(
        self,
        title: str,
        owner: User,
        description: Optional[str] = None,
        priority: TaskPriority = TaskPriority.NORMAL,
        due_date: Optional[datetime] = None
    ) -> Task:
        task = Task(
            title=title,
            description=description,
            priority=priority,
            owner_id=owner.id,
            due_date=due_date
        )
        
        return await self.task_repository.save(task)
    
    async def get_task_by_id(self, task_id: UUID, requesting_user: User) -> Task:
        """Get task by ID, ensuring user owns the task."""
        task = await self.task_repository.get_by_id_and_owner(task_id, requesting_user.id)
        
        if not task:
            raise TaskNotFoundException(f"Task with ID {task_id} not found")
        
        return task
    
    async def get_user_tasks(
        self,
        user: User,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        order_by: Optional[str] = None
    ) -> List[Task]:
        """Get all tasks for a user with optional filtering."""
        return await self.task_repository.get_all_by_owner(
            owner_id=user.id,
            status=status,
            priority=priority,
            limit=limit,
            offset=offset,
            order_by=order_by
        )
    
    async def update_task(
        self,
        task_id: UUID,
        requesting_user: User,
        title: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        due_date: Optional[datetime] = None
    ) -> Task:
        """Update task."""
        task = await self.get_task_by_id(task_id, requesting_user)
        
        # Update task fields
        if title is not None:
            task.title = title
        
        if description is not None:
            task.description = description
        
        if status is not None:
            task.status = status
        
        if priority is not None:
            task.priority = priority
        
        if due_date is not None:
            task.due_date = due_date
        
        # Update timestamp
        task.updated_at = datetime.utcnow()
        
        return await self.task_repository.save(task)
    
    async def mark_task_completed(self, task_id: UUID, requesting_user: User) -> Task:
        """Mark task as completed."""
        task = await self.get_task_by_id(task_id, requesting_user)
        task.mark_as_completed()
        
        return await self.task_repository.save(task)
    
    async def mark_task_in_progress(self, task_id: UUID, requesting_user: User) -> Task:
        """Mark task as in progress."""
        task = await self.get_task_by_id(task_id, requesting_user)
        task.mark_as_in_progress()
        
        return await self.task_repository.save(task)
    
    async def delete_task(self, task_id: UUID, requesting_user: User) -> None:
        """Delete task."""
        task = await self.get_task_by_id(task_id, requesting_user)
        await self.task_repository.delete(task_id)
    
    async def count_user_tasks(
        self, 
        user: User, 
        status: Optional[TaskStatus] = None
    ) -> int:
        """Count user tasks by status."""
        return await self.task_repository.count_by_owner(user.id, status)