"""Database configuration."""
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from typing import AsyncGenerator

from .config import get_settings

# Import Base from models (must import models to register them)
from .models.base import Base

# Import all model modules to ensure they are registered with Base's metadata
from .models import quiz as quiz_models  # noqa: F401
from .models import user as user_models  # noqa: F401
from .models import attempt as attempt_models  # noqa: F401

_engine: AsyncEngine | None = None
_AsyncSessionLocal: sessionmaker | None = None


def get_engine() -> AsyncEngine:
    """Get or create async engine."""
    global _engine, _AsyncSessionLocal
    if _engine is None:
        settings = get_settings()
        _engine = create_async_engine(
            settings.DATABASE_URL,
            echo=True,
            pool_size=10,
            max_overflow=20
        )
        _AsyncSessionLocal = sessionmaker(
            _engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    return _engine


def get_session_local() -> sessionmaker:
    """Get session factory."""
    if _AsyncSessionLocal is None:
        get_engine()  # Ensure engine and factory are initialized
    return _AsyncSessionLocal


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting database session."""
    session_factory = get_session_local()
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Initialize database tables."""
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
