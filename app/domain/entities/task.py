from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskPriority(int, Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


class Task:

    def __init__(
        self,
        title: str,
        owner_id: UUID,
        task_id: Optional[UUID] = None,
        description: Optional[str] = None,
        status: TaskStatus = TaskStatus.PENDING,
        priority: TaskPriority = TaskPriority.NORMAL,
        due_date: Optional[datetime] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = task_id or uuid4()
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.owner_id = owner_id
        self.due_date = due_date
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()

    def mark_as_completed(self) -> None:
        self.status = TaskStatus.COMPLETED
        self.updated_at = datetime.utcnow()

    def mark_as_in_progress(self) -> None:
        self.status = TaskStatus.IN_PROGRESS
        self.updated_at = datetime.utcnow()

    def mark_as_pending(self) -> None:
        self.status = TaskStatus.PENDING
        self.updated_at = datetime.utcnow()

    def cancel(self) -> None:
        self.status = TaskStatus.CANCELLED
        self.updated_at = datetime.utcnow()

    def update_details(
        self,
        title: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[TaskPriority] = None,
        due_date: Optional[datetime] = None
    ) -> None:
        if title is not None:
            self.title = title
        if description is not None:
            self.description = description
        if priority is not None:
            self.priority = priority
        if due_date is not None:
            self.due_date = due_date

        self.updated_at = datetime.utcnow()

    def set_priority(self, priority: TaskPriority) -> None:
        self.priority = priority
        self.updated_at = datetime.utcnow()

    def is_overdue(self) -> bool:
        if self.due_date is None:
            return False
        return datetime.utcnow() > self.due_date and self.status != TaskStatus.COMPLETED

    def is_completed(self) -> bool:
        return self.status == TaskStatus.COMPLETED

    def __repr__(self) -> str:
        return f"Task(id={self.id}, title={self.title}, status={self.status}, priority={self.priority})"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Task):
            return False
        return self.id == other.id
