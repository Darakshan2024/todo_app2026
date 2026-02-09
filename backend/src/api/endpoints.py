from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List, Optional

from src.database import get_async_session
from src.crud import (
    create_task, get_task_by_id, get_tasks_by_user, 
    update_task, delete_task, get_user_by_id
)
from src.models import Task
from src.schemas import (
    TaskCreate, TaskUpdate, TaskRead, TaskListResponse, 
    UserRead, MessageResponse, TaskStatus
)
from src.auth import verify_token, TokenData

router = APIRouter()


@router.get("/users/{user_id}/tasks", response_model=TaskListResponse)
async def read_tasks(
    user_id: int,
    token_data: TokenData = Depends(verify_token),
    session: AsyncSession = Depends(get_async_session),
    completed: Optional[TaskStatus] = Query(None, description="Filter by completion status"),
    limit: int = Query(50, ge=1, le=100, description="Number of tasks to return"),
    offset: int = Query(0, ge=0, description="Number of tasks to skip")
):
    """
    Retrieve tasks for a specific user.
    The user_id in the path must match the user_id in the JWT token.
    """
    # Verify that the requested user_id matches the authenticated user
    if token_data.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this user's tasks"
        )
    
    # Convert TaskStatus enum to boolean for filtering
    completed_bool = None
    if completed == TaskStatus.active:
        completed_bool = False
    elif completed == TaskStatus.completed:
        completed_bool = True
    
    tasks, total = await get_tasks_by_user(
        session, user_id, completed=completed_bool, limit=limit, offset=offset
    )
    
    return TaskListResponse(tasks=tasks, total=total)


@router.post("/users/{user_id}/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_new_task(
    user_id: int,
    task: TaskCreate,
    token_data: TokenData = Depends(verify_token),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Create a new task for a specific user.
    The user_id in the path must match the user_id in the JWT token.
    """
    # Verify that the requested user_id matches the authenticated user
    if token_data.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create tasks for this user"
        )
    
    # Verify that the user exists
    user = await get_user_by_id(session, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    db_task = await create_task(session, task, user_id)
    return db_task


@router.get("/users/{user_id}/tasks/{task_id}", response_model=TaskRead)
async def read_task(
    user_id: int,
    task_id: int,
    token_data: TokenData = Depends(verify_token),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Retrieve a specific task by ID for a specific user.
    The user_id in the path must match the user_id in the JWT token.
    """
    # Verify that the requested user_id matches the authenticated user
    if token_data.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this user's tasks"
        )
    
    task = await get_task_by_id(session, task_id, user_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task


@router.put("/users/{user_id}/tasks/{task_id}", response_model=TaskRead)
async def update_existing_task(
    user_id: int,
    task_id: int,
    task_update: TaskUpdate,
    token_data: TokenData = Depends(verify_token),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Update a specific task by ID for a specific user.
    The user_id in the path must match the user_id in the JWT token.
    """
    # Verify that the requested user_id matches the authenticated user
    if token_data.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user's tasks"
        )
    
    updated_task = await update_task(session, task_id, user_id, task_update)
    if not updated_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return updated_task


@router.delete("/users/{user_id}/tasks/{task_id}", response_model=MessageResponse)
async def delete_existing_task(
    user_id: int,
    task_id: int,
    token_data: TokenData = Depends(verify_token),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Delete a specific task by ID for a specific user.
    The user_id in the path must match the user_id in the JWT token.
    """
    # Verify that the requested user_id matches the authenticated user
    if token_data.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this user's tasks"
        )
    
    deleted = await delete_task(session, task_id, user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return MessageResponse(message="Task deleted successfully")


@router.get("/users/{user_id}", response_model=UserRead)
async def read_user(
    user_id: int,
    token_data: TokenData = Depends(verify_token),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Retrieve user profile information.
    The user_id in the path must match the user_id in the JWT token.
    """
    # Verify that the requested user_id matches the authenticated user
    if token_data.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this user's profile"
        )
    
    user = await get_user_by_id(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user