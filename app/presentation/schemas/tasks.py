"""Task schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.entities.task import TaskPriority, TaskStatus


class TaskCreateSchema(BaseModel):
    """Task creation schema."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    priority: TaskPriority = TaskPriority.NORMAL
    due_date: Optional[datetime] = None


class TaskUpdateSchema(BaseModel):
    """Task update schema."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[datetime] = None


class TaskResponseSchema(BaseModel):
    """Task response schema."""
    id: UUID
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: TaskPriority
    owner_id: UUID
    due_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TaskStatisticsSchema(BaseModel):
    """Task statistics schema."""
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    in_progress_tasks: int
    completion_rate: float


class TaskListQuerySchema(BaseModel):
    """Task list query parameters schema."""
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    limit: Optional[int] = Field(None, ge=1, le=100)
    offset: Optional[int] = Field(None, ge=0)
    order_by: Optional[str] = Field(None, pattern="^(priority|created_at|updated_at|due_date|title)$")