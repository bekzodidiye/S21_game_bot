"""Logging configuration using loguru."""
import sys
from pathlib import Path
from loguru import logger
from core.config import settings


# Remove default handler
logger.remove()

# Console handler
logger.add(
    sys.stdout,
    colorize=True,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level=settings.log_level,
)

# File handler for all logs
log_path = Path("logs")
log_path.mkdir(exist_ok=True)

logger.add(
    log_path / "bot_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="30 days",
    compression="zip",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}",
    level="DEBUG",
)

# Error logs in separate file
logger.add(
    log_path / "errors_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="90 days",
    compression="zip",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level="ERROR",
)


def get_logger(name: str):
    """Get logger instance with specific name."""
    return logger.bind(name=name)
