"""User repository."""
import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from ..models.user import User

logger = logging.getLogger(__name__)


class UserRepository:
    """Repository for user operations."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository."""
        self.session = session

    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by ID."""
        try:
            stmt = select(User).where(User.id == user_id)
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Error fetching user {user_id}: {e}")
            raise

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        try:
            stmt = select(User).where(func.lower(User.email) == func.lower(email))
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Error fetching user by email {email}: {e}")
            raise

    async def create(self, name: str, email: str) -> User:
        """Create a new user."""
        try:
            user = User(name=name, email=email)
            self.session.add(user)
            await self.session.flush()
            await self.session.refresh(user)
            return user
        except SQLAlchemyError as e:
            logger.error(f"Error creating user: {e}")
            raise

    async def get_or_create(self, name: str, email: str) -> User:
        """Get user by email or create if not exists."""
        user = await self.get_by_email(email)
        if user:
            return user
        return await self.create(name, email)
