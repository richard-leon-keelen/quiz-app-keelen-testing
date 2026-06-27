"""Notification repository."""
import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from ..models.attempt import Notification, NotificationStatus

logger = logging.getLogger(__name__)


class NotificationRepository:
    """Repository for notification operations."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository."""
        self.session = session

    async def create(
        self,
        attempt_id: UUID,
        user_email: str,
        user_name: str,
        quiz_title: str
    ) -> Notification:
        """Create a notification record."""
        try:
            notification = Notification(
                attempt_id=attempt_id,
                user_email=user_email,
                user_name=user_name,
                quiz_title=quiz_title,
                status=NotificationStatus.PENDING
            )
            self.session.add(notification)
            await self.session.flush()
            await self.session.refresh(notification)
            return notification
        except SQLAlchemyError as e:
            logger.error(f"Error creating notification: {e}")
            raise

    async def update_status(
        self,
        notification_id: UUID,
        status: NotificationStatus,
        sent_at=None,
        error_message: Optional[str] = None
    ) -> Optional[Notification]:
        """Update notification status."""
        try:
            stmt = select(Notification).where(Notification.id == notification_id)
            result = await self.session.execute(stmt)
            notification = result.scalar_one_or_none()

            if notification:
                notification.status = status
                if sent_at:
                    notification.sent_at = sent_at
                if error_message:
                    notification.error_message = error_message

                await self.session.merge(notification)
                await self.session.refresh(notification)

            return notification
        except SQLAlchemyError as e:
            logger.error(f"Error updating notification {notification_id}: {e}")
            raise
