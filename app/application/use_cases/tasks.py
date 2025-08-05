from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel

from app.application.services.task_service import TaskService
from app.domain.entities.task import Task, TaskPriority, TaskStatus
from app.domain.entities.user import User
from app.infrastructure.repositories.task_repository import TaskRepository


class CreateTaskRequest(BaseModel):
    """Create task request."""
    title: str
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.NORMAL
    due_date: Optional[datetime] = None


class UpdateTaskRequest(BaseModel):
    """Update task request."""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[datetime] = None


class GetTasksRequest(BaseModel):
    """Get tasks request."""
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    limit: Optional[int] = None
    offset: Optional[int] = None
    order_by: Optional[str] = None


class TaskUseCases:
    """Task use cases."""

    def __init__(
        self,
        task_service: TaskService,
        task_repository: TaskRepository
    ):
        self.task_service = task_service
        self.task_repository = task_repository

    async def create_task(self, request: CreateTaskRequest, user: User) -> Task:
        """Create a new task."""
        return await self.task_service.create_task(
            title=request.title,
            description=request.description,
            priority=request.priority,
            owner=user,
            due_date=request.due_date
        )

    async def get_task(self, task_id: UUID, user: User) -> Task:
        """Get a specific task."""
        return await self.task_service.get_task_by_id(task_id, user)

    async def get_user_tasks(self, request: GetTasksRequest, user: User) -> List[Task]:
        """Get user's tasks with filtering and pagination."""
        return await self.task_service.get_user_tasks(
            user=user,
            status=request.status,
            priority=request.priority,
            limit=request.limit,
            offset=request.offset,
            order_by=request.order_by
        )

    async def update_task(self, task_id: UUID, request: UpdateTaskRequest, user: User) -> Task:
        """Update a task."""
        return await self.task_service.update_task(
            task_id=task_id,
            requesting_user=user,
            title=request.title,
            description=request.description,
            status=request.status,
            priority=request.priority,
            due_date=request.due_date
        )

    async def mark_task_completed(self, task_id: UUID, user: User) -> Task:
        """Mark task as completed."""
        return await self.task_service.mark_task_completed(task_id, user)

    async def mark_task_in_progress(self, task_id: UUID, user: User) -> Task:
        """Mark task as in progress."""
        return await self.task_service.mark_task_in_progress(task_id, user)

    async def delete_task(self, task_id: UUID, user: User) -> None:
        """Delete a task."""
        await self.task_service.delete_task(task_id, user)

    async def get_task_statistics(self, user: User) -> dict:
        """Get task statistics for user."""
        total_tasks = await self.task_service.count_user_tasks(user)
        completed_tasks = await self.task_service.count_user_tasks(user, TaskStatus.COMPLETED)
        pending_tasks = await self.task_service.count_user_tasks(user, TaskStatus.PENDING)
        in_progress_tasks = await self.task_service.count_user_tasks(user, TaskStatus.IN_PROGRESS)

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "in_progress_tasks": in_progress_tasks,
            "completion_rate": completed_tasks / total_tasks if total_tasks > 0 else 0
        }
