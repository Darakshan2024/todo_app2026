from sqlmodel import select, update, delete
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.exc import NoResultFound
from typing import List, Optional
from datetime import datetime

from src.models import Task, User
from src.schemas import TaskCreate, TaskUpdate


async def create_task(session: AsyncSession, task_data: TaskCreate, user_id: int) -> Task:
    """Create a new task for a user"""
    task = Task(
        title=task_data.title,
        description=task_data.description,
        completed=task_data.completed,
        user_id=user_id
    )
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


async def get_task_by_id(session: AsyncSession, task_id: int, user_id: int) -> Optional[Task]:
    """Get a specific task by ID for a user"""
    statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    result = await session.execute(statement)
    try:
        task = result.one().one()
        return task
    except NoResultFound:
        return None


async def get_tasks_by_user(
    session: AsyncSession, 
    user_id: int, 
    completed: Optional[bool] = None,
    limit: int = 50,
    offset: int = 0
) -> tuple[List[Task], int]:
    """Get all tasks for a user with optional filtering"""
    # Base query
    statement = select(Task).where(Task.user_id == user_id)
    
    # Apply completion filter if specified
    if completed is not None:
        statement = statement.where(Task.completed == completed)
    
    # Count total for pagination
    count_statement = select(Task).where(Task.user_id == user_id)
    if completed is not None:
        count_statement = count_statement.where(Task.completed == completed)
    
    count_result = await session.execute(count_statement)
    total = len(count_result.all())
    
    # Apply ordering and pagination
    statement = statement.order_by(Task.created_at.desc()).offset(offset).limit(limit)
    result = await session.execute(statement)
    tasks = result.scalars().all()
    
    return tasks, total


async def update_task(
    session: AsyncSession, 
    task_id: int, 
    user_id: int, 
    task_update: TaskUpdate
) -> Optional[Task]:
    """Update an existing task for a user"""
    # First, get the existing task
    statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    result = await session.execute(statement)
    try:
        task = result.one().one()
    except NoResultFound:
        return None
    
    # Update the task with provided values
    update_data = task_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)
    
    # Update the updated_at timestamp
    task.updated_at = datetime.utcnow()
    
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


async def delete_task(session: AsyncSession, task_id: int, user_id: int) -> bool:
    """Delete a task for a user"""
    statement = delete(Task).where(Task.id == task_id, Task.user_id == user_id)
    result = await session.execute(statement)
    await session.commit()
    
    # Return True if a row was deleted, False otherwise
    return result.rowcount > 0


async def get_user_by_id(session: AsyncSession, user_id: int) -> Optional[User]:
    """Get a user by ID"""
    statement = select(User).where(User.id == user_id)
    result = await session.execute(statement)
    try:
        user = result.one().one()
        return user
    except NoResultFound:
        return None