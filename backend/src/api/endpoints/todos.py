from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from ...database import get_session
from ...api.deps import get_db_user
from ...models.user import User
from ...models.todo import Todo, TodoBase

router = APIRouter(prefix="/api/todos", tags=["todos"])

@router.post("/", response_model=Todo)
async def create_todo(
    todo_in: TodoBase,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_db_user)
):
    todo = Todo(**todo_in.model_dump(), user_id=current_user.id)
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo

@router.get("/", response_model=List[Todo])
async def list_todos(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_db_user)
):
    statement = select(Todo).where(Todo.user_id == current_user.id)
    return session.exec(statement).all()

@router.put("/{todo_id}", response_model=Todo)
async def update_todo(
    todo_id: UUID,
    todo_in: TodoBase,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_db_user)
):
    todo = session.get(Todo, todo_id)
    if not todo or todo.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Todo not found")

    for key, value in todo_in.model_dump().items():
        setattr(todo, key, value)

    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo

@router.delete("/{todo_id}")
async def delete_todo(
    todo_id: UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_db_user)
):
    todo = session.get(Todo, todo_id)
    if not todo or todo.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Todo not found")

    session.delete(todo)
    session.commit()
    return {"status": "success"}
