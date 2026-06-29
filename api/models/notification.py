"""Notification model for scheduled reminders."""
from datetime import datetime
from typing import Optional
from sqlalchemy import BigInteger, String, Text, DateTime, Boolean, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from typing import TYPE_CHECKING

from core.database import Base

if TYPE_CHECKING:
    from api.models.user import User


class NotificationType(str, enum.Enum):
    """Types of notifications."""
    TOURNAMENT_START = "tournament_start"
    MATCH_READY = "match_ready"
    MATCH_REMINDER = "match_reminder"
    RESULT_REMINDER = "result_reminder"
    REGISTRATION_CLOSING = "registration_closing"
    TOURNAMENT_COMPLETE = "tournament_complete"
    LEADERBOARD_UPDATE = "leaderboard_update"
    CUSTOM = "custom"


class Notification(Base):
    """Scheduled notification/reminder."""
    
    __tablename__ = "notifications"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    # Notification details
    type: Mapped[NotificationType] = mapped_column(SQLEnum(NotificationType), nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Related entities
    event_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    match_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    
    # Scheduling
    scheduled_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Error handling
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="notifications")
    
    def __repr__(self) -> str:
        return f"<Notification(user_id={self.user_id}, type={self.type}, is_sent={self.is_sent})>"
