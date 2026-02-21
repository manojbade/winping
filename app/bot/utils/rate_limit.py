"""Rate limiting utility for bot commands"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Tuple

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RateLimit


async def check_rate_limit(
    session: AsyncSession,
    user_id: int,
    action_type: str,
    max_count: int,
    window_hours: int = 1
) -> Tuple[bool, int, datetime | None]:
    """
    Check if user has exceeded rate limit for an action.

    Args:
        session: Database session
        user_id: User ID
        action_type: Action type (e.g., 'spiral_request', 'win_submission')
        max_count: Maximum actions allowed in window
        window_hours: Time window in hours

    Returns:
        Tuple of (allowed, remaining, reset_at)
        - allowed: True if action is allowed
        - remaining: Number of actions remaining
        - reset_at: When the limit will reset
    """
    now = datetime.utcnow()  # Use naive datetime for database
    window_start = now - timedelta(hours=window_hours)

    # Get or create rate limit record
    result = await session.execute(
        select(RateLimit).where(
            RateLimit.user_id == user_id,
            RateLimit.action_type == action_type
        )
    )
    rate_limit = result.scalar_one_or_none()

    # If no record exists, create one
    if rate_limit is None:
        rate_limit = RateLimit(
            user_id=user_id,
            action_type=action_type,
            action_count=1,
            window_start=now
        )
        session.add(rate_limit)
        await session.commit()

        reset_at = now + timedelta(hours=window_hours)
        return True, max_count - 1, reset_at

    # Check if window has expired
    if rate_limit.window_start < window_start:
        # Reset window
        rate_limit.action_count = 1
        rate_limit.window_start = now
        await session.commit()

        reset_at = now + timedelta(hours=window_hours)
        return True, max_count - 1, reset_at

    # Check if limit exceeded
    if rate_limit.action_count >= max_count:
        reset_at = rate_limit.window_start + timedelta(hours=window_hours)
        return False, 0, reset_at

    # Increment count
    rate_limit.action_count += 1
    await session.commit()

    reset_at = rate_limit.window_start + timedelta(hours=window_hours)
    remaining = max_count - rate_limit.action_count
    return True, remaining, reset_at


async def reset_rate_limit(
    session: AsyncSession,
    user_id: int,
    action_type: str
) -> None:
    """
    Reset rate limit for a specific user and action.

    Args:
        session: Database session
        user_id: User ID
        action_type: Action type to reset
    """
    await session.execute(
        delete(RateLimit).where(
            RateLimit.user_id == user_id,
            RateLimit.action_type == action_type
        )
    )
    await session.commit()


def format_time_remaining(reset_at: datetime) -> str:
    """
    Format time remaining until rate limit reset.

    Args:
        reset_at: When the rate limit will reset

    Returns:
        Human-readable time string (e.g., "45 minutes", "2 hours")
    """
    now = datetime.utcnow()  # Use naive datetime
    remaining = reset_at - now

    if remaining.total_seconds() <= 0:
        return "now"

    hours = int(remaining.total_seconds() // 3600)
    minutes = int((remaining.total_seconds() % 3600) // 60)

    if hours > 0:
        return f"{hours} hour{'s' if hours > 1 else ''}"
    elif minutes > 0:
        return f"{minutes} minute{'s' if minutes > 1 else ''}"
    else:
        return "less than a minute"
