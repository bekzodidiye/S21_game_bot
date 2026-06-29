"""Event and EventParticipant models."""
from datetime import datetime
from typing import Optional, List
from sqlalchemy import BigInteger, String, Integer, DateTime, Text, Enum as SQLEnum, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from typing import TYPE_CHECKING

from core.database import Base

if TYPE_CHECKING:
    from api.models.user import User
    from api.models.match import Match


class GameType(str, enum.Enum):
    """Supported game types."""
    PUBG_MOBILE = "pubg_mobile"
    MLBB = "mlbb"
    EFOOTBALL = "efootball"
    FREE_FIRE = "free_fire"
    CLASH_ROYALE = "clash_royale"
    OTHER = "other"


class EventFormat(str, enum.Enum):
    """Tournament format types."""
    SINGLE_ELIMINATION = "single_elimination"
    DOUBLE_ELIMINATION = "double_elimination"
    ROUND_ROBIN = "round_robin"
    GROUP_STAGE = "group_stage"
    SWISS = "swiss"


class EventStatus(str, enum.Enum):
    """Event lifecycle status."""
    DRAFT = "draft"  # Being created
    REGISTRATION = "registration"  # Open for registration
    READY = "ready"  # Registration closed, ready to start
    IN_PROGRESS = "in_progress"  # Tournament ongoing
    COMPLETED = "completed"  # Finished
    CANCELLED = "cancelled"  # Cancelled by admin


class Event(Base):
    """Tournament/Event model."""
    
    __tablename__ = "events"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    game_type: Mapped[GameType] = mapped_column(SQLEnum(GameType), nullable=False)
    format: Mapped[EventFormat] = mapped_column(SQLEnum(EventFormat), nullable=False)
    
    # Participants
    max_participants: Mapped[int] = mapped_column(Integer, nullable=False)
    current_participants: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Prize and rules
    prize: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rules: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Schedule
    registration_deadline: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Status
    status: Mapped[EventStatus] = mapped_column(
        SQLEnum(EventStatus), default=EventStatus.DRAFT, nullable=False
    )
    
    # Bracket data (JSON stored as text)
    bracket_image_id: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    current_round: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Winners (for completed events)
    first_place_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    second_place_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    third_place_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    
    # Announcement
    announcement_message_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    
    # Metadata
    created_by: Mapped[int] = mapped_column(BigInteger, nullable=False)  # Admin user_id
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    
    # Relationships
    participants: Mapped[List["EventParticipant"]] = relationship(
        "EventParticipant", back_populates="event", cascade="all, delete-orphan"
    )
    matches: Mapped[List["Match"]] = relationship(
        "Match", back_populates="event", cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Event(id={self.id}, title={self.title}, status={self.status})>"
    
    @property
    def is_full(self) -> bool:
        """Check if event has reached max participants."""
        return self.current_participants >= self.max_participants
    
    @property
    def is_registration_open(self) -> bool:
        """Check if registration is currently open."""
        return self.status == EventStatus.REGISTRATION and not self.is_full


class EventParticipant(Base):
    """Participant registration for an event."""
    
    __tablename__ = "event_participants"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    # Bracket position
    seed_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    # Placement
    final_position: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_waitlist: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    registered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    event: Mapped["Event"] = relationship("Event", back_populates="participants")
    user: Mapped["User"] = relationship("User", back_populates="event_participations")
    
    def __repr__(self) -> str:
        return f"<EventParticipant(event_id={self.event_id}, user_id={self.user_id})>"
