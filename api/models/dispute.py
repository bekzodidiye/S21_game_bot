"""Dispute model for contested match results."""
from datetime import datetime
from typing import Optional
from sqlalchemy import BigInteger, Text, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from typing import TYPE_CHECKING

from core.database import Base

if TYPE_CHECKING:
    from api.models.match import Match


class DisputeStatus(str, enum.Enum):
    """Dispute resolution status."""
    OPEN = "open"  # Dispute filed, pending review
    UNDER_REVIEW = "under_review"  # Admin/moderator reviewing
    RESOLVED = "resolved"  # Resolved with decision
    REJECTED = "rejected"  # Dispute rejected
    REMATCH = "rematch"  # Rematch ordered


class DisputeResolution(str, enum.Enum):
    """Dispute resolution outcome."""
    FAVOR_PLAYER1 = "favor_player1"
    FAVOR_PLAYER2 = "favor_player2"
    REMATCH = "rematch"
    NO_CONTEST = "no_contest"
    BAN_ISSUED = "ban_issued"


class Dispute(Base):
    """Dispute/protest for a match result."""
    
    __tablename__ = "disputes"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    match_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reporter_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    
    # Dispute details
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    evidence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # Additional evidence/notes
    
    # Status and resolution
    status: Mapped[DisputeStatus] = mapped_column(
        SQLEnum(DisputeStatus), default=DisputeStatus.OPEN, nullable=False
    )
    resolution: Mapped[Optional[DisputeResolution]] = mapped_column(
        SQLEnum(DisputeResolution), nullable=True
    )
    resolution_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Resolution info
    resolved_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)  # Admin/moderator user_id
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    
    # Relationships
    match: Mapped["Match"] = relationship("Match", back_populates="disputes")
    
    def __repr__(self) -> str:
        return f"<Dispute(id={self.id}, match_id={self.match_id}, status={self.status})>"
