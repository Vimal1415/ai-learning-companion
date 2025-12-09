# backend/db.py
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# ------------------------------
# DATABASE URL
# ------------------------------
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:Monkeymat#1415@db.lfxrhnjfvkynknsfxnyj.supabase.co:5432/postgres"
)

# ------------------------------
# CREATE ASYNC ENGINE
# ------------------------------
engine = create_async_engine(DATABASE_URL, echo=True, future=True)

# ------------------------------
# ASYNC SESSION FACTORY
# ------------------------------
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# ------------------------------
# BASE MODEL
# ------------------------------
Base = declarative_base()

# ------------------------------
# DEPENDENCY
# ------------------------------
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session