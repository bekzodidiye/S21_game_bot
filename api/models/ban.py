"""Ban model for user moderation."""
from datetime import datetime
from typing import Optional
from sqlalchemy import BigInteger, String, Text, DateTime, Boolean, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from typing import TYPE_CHECKING

from core.database import Base

if TYPE_CHECKING:
    from api.models.user import User


class BanType(str, enum.Enum):
    """Types of bans."""
    TEMPORARY = "temporary"  # Time-limited ban
    PERMANENT = "permanent"  # Permanent ban
    WARNING = "warning"  # Not a ban, just a warning (strike)


class Ban(Base):
    """Ban/warning record for user moderation."""
    
    __tablename__ = "bans"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    # Ban details
    ban_type: Mapped[BanType] = mapped_column(SQLEnum(BanType), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Duration
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Who issued the ban
    banned_by: Mapped[int] = mapped_column(BigInteger, nullable=False)  # Admin/moderator user_id
    banned_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Revocation
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    revoked_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    revocation_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="bans")
    
    def __repr__(self) -> str:
        return f"<Ban(user_id={self.user_id}, type={self.ban_type}, is_active={self.is_active})>"
    
    @property
    def is_expired(self) -> bool:
        """Check if temporary ban has expired."""
        if self.ban_type != BanType.TEMPORARY or not self.expires_at:
            return False
        return datetime.utcnow() >= self.expires_at
