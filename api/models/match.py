"""Match and MatchScreenshot models."""
from datetime import datetime
from typing import Optional, List
from sqlalchemy import BigInteger, String, Integer, DateTime, Text, Enum as SQLEnum, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from typing import TYPE_CHECKING

from core.database import Base

if TYPE_CHECKING:
    from api.models.event import Event
    from api.models.dispute import Dispute


class MatchStatus(str, enum.Enum):
    """Match lifecycle status."""
    SCHEDULED = "scheduled"  # Match created, waiting for players
    IN_PROGRESS = "in_progress"  # Players notified, match ongoing
    AWAITING_RESULT = "awaiting_result"  # Waiting for result submission
    AWAITING_CONFIRMATION = "awaiting_confirmation"  # One player submitted, waiting for confirmation
    DISPUTED = "disputed"  # Result disputed, admin review needed
    COMPLETED = "completed"  # Match finished, result confirmed
    CANCELLED = "cancelled"  # Match cancelled


class Match(Base):
    """Match model representing a single game between players."""
    
    __tablename__ = "matches"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    # Match details
    round_number: Mapped[int] = mapped_column(Integer, nullable=False)
    match_number: Mapped[int] = mapped_column(Integer, nullable=False)  # Match number within round
    
    # Players
    player1_id: Mapped[Optional[int]] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    player2_id: Mapped[Optional[int]] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    
    # Result
    winner_id: Mapped[Optional[int]] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    player1_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    player2_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    # Result submission
    result_submitted_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    result_submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    result_confirmed_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    result_confirmed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Status
    status: Mapped[MatchStatus] = mapped_column(
        SQLEnum(MatchStatus), default=MatchStatus.SCHEDULED, nullable=False
    )
    
    # Additional info
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Timestamps
    scheduled_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    event: Mapped["Event"] = relationship("Event", back_populates="matches")
    screenshots: Mapped[List["MatchScreenshot"]] = relationship(
        "MatchScreenshot", back_populates="match", cascade="all, delete-orphan"
    )
    disputes: Mapped[List["Dispute"]] = relationship(
        "Dispute", back_populates="match", cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Match(id={self.id}, event_id={self.event_id}, round={self.round_number})>"
    
    @property
    def is_bye(self) -> bool:
        """Check if this is a bye match (one player missing)."""
        return self.player1_id is None or self.player2_id is None


class MatchScreenshot(Base):
    """Screenshot proof for match results."""
    
    __tablename__ = "match_screenshots"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    match_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    
    # Telegram file info
    file_id: Mapped[str] = mapped_column(String(256), nullable=False)
    file_unique_id: Mapped[str] = mapped_column(String(256), nullable=False)
    
    # Optional metadata
    caption: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    match: Mapped["Match"] = relationship("Match", back_populates="screenshots")
    
    def __repr__(self) -> str:
        return f"<MatchScreenshot(match_id={self.match_id}, user_id={self.user_id})>"
