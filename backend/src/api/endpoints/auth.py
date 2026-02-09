from typing import Optional, Any
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlmodel import Session, select
from ...database import get_session
from ...models.user import User

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/signup")
async def signup(request: Request, session: Session = Depends(get_session)):
    data = await request.json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        raise HTTPException(status_code=400, detail="Missing email or password")

    # Check if user exists
    statement = select(User).where(User.email == email)
    existing_user = session.exec(statement).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    user = User(email=email, hashed_password=password)
    session.add(user)
    session.commit()
    session.refresh(user)
    return {"user": user}

@router.post("/signin")
async def signin(request: Request, session: Session = Depends(get_session)):
    data = await request.json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        raise HTTPException(status_code=400, detail="Missing email or password")

    statement = select(User).where(User.email == email)
    user = session.exec(statement).first()

    if not user or user.hashed_password != password:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {"user": user}

@router.get("/get-session")
async def get_session_info(session: Session = Depends(get_session)):
    # Standard Better Auth endpoint is /get-session
    return {"user": None}

