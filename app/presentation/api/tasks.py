from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from dependency_injector.wiring import Provide, inject

from app.application.use_cases.tasks import (
    CreateTaskRequest,
    GetTasksRequest,
    TaskUseCases,
    UpdateTaskRequest,
)
from app.core.container import Container
from app.domain.entities.task import TaskPriority, TaskStatus
from app.domain.entities.user import User
from app.domain.exceptions import TaskNotFoundException, UnauthorizedTaskAccessException
from app.presentation.dependencies import get_current_user
from app.presentation.schemas.tasks import (
    TaskCreateSchema,
    TaskResponseSchema,
    TaskStatisticsSchema,
    TaskUpdateSchema,
)

tasks_router = APIRouter(prefix="/tasks", tags=["Tasks"])


@tasks_router.post("/", response_model=TaskResponseSchema, status_code=status.HTTP_201_CREATED)
@inject
async def create_task(
    task_data: TaskCreateSchema,
    current_user: User = Depends(get_current_user),
    task_use_cases: TaskUseCases = Depends(Provide[Container.task_use_cases])
):
    request = CreateTaskRequest(
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        due_date=task_data.due_date
    )
    
    task = await task_use_cases.create_task(request, current_user)
    
    return TaskResponseSchema(
        id=task.id,
        title=task.title,
        description=task.description,
        status=task.status,
        priority=task.priority,
        owner_id=task.owner_id,
        due_date=task.due_date,
        created_at=task.created_at,
        updated_at=task.updated_at
    )


@tasks_router.get("/", response_model=List[TaskResponseSchema])
@inject
async def get_tasks(
    status: TaskStatus = Query(None),
    priority: TaskPriority = Query(None),
    limit: int = Query(None, ge=1, le=100),
    offset: int = Query(None, ge=0),
    order_by: str = Query(None, pattern="^(priority|created_at|updated_at|due_date|title)$"),
    current_user: User = Depends(get_current_user),
    task_use_cases: TaskUseCases = Depends(Provide[Container.task_use_cases])
):
    request = GetTasksRequest(
        status=status,
        priority=priority,
        limit=limit,
        offset=offset,
        order_by=order_by
    )
    
    tasks = await task_use_cases.get_user_tasks(request, current_user)
    
    return [
        TaskResponseSchema(
            id=task.id,
            title=task.title,
            description=task.description,
            status=task.status,
            priority=task.priority,
            owner_id=task.owner_id,
            due_date=task.due_date,
            created_at=task.created_at,
            updated_at=task.updated_at
        )
        for task in tasks
    ]


@tasks_router.get("/statistics", response_model=TaskStatisticsSchema)
@inject
async def get_task_statistics(
    current_user: User = Depends(get_current_user),
    task_use_cases: TaskUseCases = Depends(Provide[Container.task_use_cases])
):
    stats = await task_use_cases.get_task_statistics(current_user)
    
    return TaskStatisticsSchema(**stats)


@tasks_router.get("/{task_id}", response_model=TaskResponseSchema)
@inject
async def get_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    task_use_cases: TaskUseCases = Depends(Provide[Container.task_use_cases])
):
    try:
        task = await task_use_cases.get_task(task_id, current_user)
        
        return TaskResponseSchema(
            id=task.id,
            title=task.title,
            description=task.description,
            status=task.status,
            priority=task.priority,
            owner_id=task.owner_id,
            due_date=task.due_date,
            created_at=task.created_at,
            updated_at=task.updated_at
        )
    
    except TaskNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@tasks_router.put("/{task_id}", response_model=TaskResponseSchema)
@inject
async def update_task(
    task_id: UUID,
    task_data: TaskUpdateSchema,
    current_user: User = Depends(get_current_user),
    task_use_cases: TaskUseCases = Depends(Provide[Container.task_use_cases])
):
    try:
        request = UpdateTaskRequest(
            title=task_data.title,
            description=task_data.description,
            status=task_data.status,
            priority=task_data.priority,
            due_date=task_data.due_date
        )
        
        task = await task_use_cases.update_task(task_id, request, current_user)
        
        return TaskResponseSchema(
            id=task.id,
            title=task.title,
            description=task.description,
            status=task.status,
            priority=task.priority,
            owner_id=task.owner_id,
            due_date=task.due_date,
            created_at=task.created_at,
            updated_at=task.updated_at
        )
    
    except TaskNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except UnauthorizedTaskAccessException as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@tasks_router.patch("/{task_id}/complete", response_model=TaskResponseSchema)
@inject
async def mark_task_completed(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    task_use_cases: TaskUseCases = Depends(Provide[Container.task_use_cases])
):
    try:
        task = await task_use_cases.mark_task_completed(task_id, current_user)
        
        return TaskResponseSchema(
            id=task.id,
            title=task.title,
            description=task.description,
            status=task.status,
            priority=task.priority,
            owner_id=task.owner_id,
            due_date=task.due_date,
            created_at=task.created_at,
            updated_at=task.updated_at
        )
    
    except TaskNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@tasks_router.patch("/{task_id}/in-progress", response_model=TaskResponseSchema)
@inject
async def mark_task_in_progress(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    task_use_cases: TaskUseCases = Depends(Provide[Container.task_use_cases])
):
    try:
        task = await task_use_cases.mark_task_in_progress(task_id, current_user)
        
        return TaskResponseSchema(
            id=task.id,
            title=task.title,
            description=task.description,
            status=task.status,
            priority=task.priority,
            owner_id=task.owner_id,
            due_date=task.due_date,
            created_at=task.created_at,
            updated_at=task.updated_at
        )
    
    except TaskNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@tasks_router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
@inject
async def delete_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    task_use_cases: TaskUseCases = Depends(Provide[Container.task_use_cases])
):
    try:
        await task_use_cases.delete_task(task_id, current_user)
    
    except TaskNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )