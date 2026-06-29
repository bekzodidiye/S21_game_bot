"""ELO history model for tracking rating changes."""
from datetime import datetime
from typing import Optional
from sqlalchemy import BigInteger, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from core.database import Base

if TYPE_CHECKING:
    from api.models.user import User


class EloHistory(Base):
    """ELO rating change history."""
    
    __tablename__ = "elo_history"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    match_id: Mapped[Optional[int]] = mapped_column(
        BigInteger, ForeignKey("matches.id", ondelete="SET NULL"), nullable=True
    )
    
    # Rating change
    old_score: Mapped[int] = mapped_column(Integer, nullable=False)
    new_score: Mapped[int] = mapped_column(Integer, nullable=False)
    delta: Mapped[int] = mapped_column(Integer, nullable=False)  # Can be negative
    
    # Opponent info (for context)
    opponent_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    opponent_old_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="elo_history")
    
    def __repr__(self) -> str:
        return f"<EloHistory(user_id={self.user_id}, delta={self.delta}, new_score={self.new_score})>"
