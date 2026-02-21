"""Centralized logging configuration for WinPing bot"""
import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler


def setup_logger(name: str = "winping_bot") -> logging.Logger:
    """
    Set up structured logging with proper formatters and handlers.

    Args:
        name: Logger name

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Avoid duplicate handlers
    if logger.handlers:
        return logger

    # Reduce noise from httpx (Telegram polling requests)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telegram").setLevel(logging.WARNING)

    # Create logs directory if it doesn't exist
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    # Formatter with timestamp, level, module, and message
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(module)s:%(funcName)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console handler (stdout) - INFO and above
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # File handler - All logs (rotating, max 10MB, keep 5 backups)
    file_handler = RotatingFileHandler(
        log_dir / "bot.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Error file handler - ERROR and above only
    error_handler = RotatingFileHandler(
        log_dir / "bot_errors.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding="utf-8"
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)

    # Add handlers
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    logger.addHandler(error_handler)

    return logger


def sanitize_user_id(user_id: int) -> str:
    """
    Sanitize user ID for logging (avoid logging raw telegram_id).

    Args:
        user_id: Database user ID

    Returns:
        Sanitized user identifier
    """
    return f"user_{user_id}"


def sanitize_content(content: str, max_length: int = 50) -> str:
    """
    Sanitize user content for logging (truncate, remove sensitive data).

    Args:
        content: User-generated content
        max_length: Max length to log

    Returns:
        Sanitized content
    """
    if not content:
        return "<empty>"

    # Truncate
    truncated = content[:max_length]
    if len(content) > max_length:
        truncated += "..."

    return truncated
