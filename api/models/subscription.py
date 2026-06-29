"""Subscription channel model."""
from datetime import datetime
from typing import Optional
from sqlalchemy import BigInteger, String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from core.database import Base


class Subscription(Base):
    """Channel subscription requirement model."""
    
    __tablename__ = "subscriptions"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    channel_id: Mapped[int] = mapped_column(BigInteger, nullable=False, unique=True, index=True)
    channel_username: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    channel_title: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    channel_link: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    order: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)  # Display order
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    created_by: Mapped[int] = mapped_column(BigInteger, nullable=False)  # Admin who added
    
    def __repr__(self) -> str:
        return f"<Subscription(channel_id={self.channel_id}, username={self.channel_username})>"
