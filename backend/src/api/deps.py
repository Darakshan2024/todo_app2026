from fastapi import Depends, HTTPException, status
from sqlmodel import Session
from ..database import get_session
from ..auth import get_current_user
from ..models.user import User

async def get_db_user(
    session: Session = Depends(get_session),
    auth_user = Depends(get_current_user)
) -> User:
    # Logic to fetch user from DB based on auth session
    # For now, placeholder error to ensure protect routes fail without auth
    if not auth_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return auth_user
