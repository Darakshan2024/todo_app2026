from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from typing import AsyncGenerator
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from backend directory specifically
backend_dir = Path(__file__).parent.parent.resolve()
env_path = backend_dir / ".env"
load_dotenv(dotenv_path=env_path, override=True)

# Get database URL from environment - prioritize BACKEND_DATABASE_URL for backend
DATABASE_URL = os.getenv("BACKEND_DATABASE_URL", os.getenv("DATABASE_URL", "postgresql+asyncpg://todo_user:todo_password@localhost:5432/todo_db"))  # Use PostgreSQL with asyncpg

# Create async engine
engine = create_async_engine(DATABASE_URL, echo=True)

# Create async session maker
AsyncSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=AsyncSession
)

async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session