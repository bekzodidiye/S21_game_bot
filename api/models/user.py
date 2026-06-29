"""User and GameProfile models."""
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING
from sqlalchemy import BigInteger, String, Integer, Boolean, DateTime, Float, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from core.database import Base

if TYPE_CHECKING:
    from api.models.event import EventParticipant
    from api.models.elo import EloHistory
    from api.models.notification import Notification
    from api.models.ban import Ban


class League(str, enum.Enum):
    """Player league based on ELO rating."""
    BRONZE = "bronze"
    SILVER = "silver"
    GOLD = "gold"
    PLATINUM = "platinum"
    DIAMOND = "diamond"
    MASTER = "master"
    GRANDMASTER = "grandmaster"
    CHALLENGER = "challenger"


class GameType(str, enum.Enum):
    """Supported game types."""
    PUBG_MOBILE = "pubg_mobile"
    MLBB = "mlbb"
    EFOOTBALL = "efootball"
    FREE_FIRE = "free_fire"
    CLASH_ROYALE = "clash_royale"
    OTHER = "other"


class User(Base):
    """User model representing a registered player."""
    
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)
    username: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    full_name: Mapped[str] = mapped_column(String(256), nullable=False)
    
    # Rating and statistics
    elo_score: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    league: Mapped[League] = mapped_column(SQLEnum(League), default=League.BRONZE, nullable=False)
    total_matches: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wins: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    losses: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    win_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    
    # Moderation
    strike_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_banned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Roles
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_moderator: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    last_activity: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    game_profiles: Mapped[List["GameProfile"]] = relationship(
        "GameProfile", back_populates="user", cascade="all, delete-orphan"
    )
    event_participations: Mapped[List["EventParticipant"]] = relationship(
        "EventParticipant", back_populates="user", cascade="all, delete-orphan"
    )
    elo_history: Mapped[List["EloHistory"]] = relationship(
        "EloHistory", back_populates="user", cascade="all, delete-orphan"
    )
    notifications: Mapped[List["Notification"]] = relationship(
        "Notification", back_populates="user", cascade="all, delete-orphan"
    )
    bans: Mapped[List["Ban"]] = relationship(
        "Ban", back_populates="user", cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, telegram_id={self.telegram_id}, username={self.username})>"
    
    def update_win_rate(self) -> None:
        """Calculate and update win rate."""
        if self.total_matches > 0:
            self.win_rate = round((self.wins / self.total_matches) * 100, 2)
        else:
            self.win_rate = 0.0
    
    def calculate_league(self) -> League:
        """Calculate league based on ELO score."""
        if self.elo_score >= 2400:
            return League.CHALLENGER
        elif self.elo_score >= 2200:
            return League.GRANDMASTER
        elif self.elo_score >= 2000:
            return League.MASTER
        elif self.elo_score >= 1800:
            return League.DIAMOND
        elif self.elo_score >= 1600:
            return League.PLATINUM
        elif self.elo_score >= 1400:
            return League.GOLD
        elif self.elo_score >= 1200:
            return League.SILVER
        else:
            return League.BRONZE


class GameProfile(Base):
    """Game-specific profile for a user."""
    
    __tablename__ = "game_profiles"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    
    game_type: Mapped[GameType] = mapped_column(SQLEnum(GameType), nullable=False)
    game_id: Mapped[str] = mapped_column(String(256), nullable=False)
    nickname: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    
    # Game-specific data (JSON can be used for flexible storage)
    server: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)  # For MLBB, etc.
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="game_profiles")
    
    def __repr__(self) -> str:
        return f"<GameProfile(user_id={self.user_id}, game_type={self.game_type}, game_id={self.game_id})>"
