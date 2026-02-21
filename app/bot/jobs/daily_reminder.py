"""Daily reminder job for Telegram users"""
from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select, func
from telegram import Bot

from app.database import AsyncSessionLocal
from app.models import User, Win, MessageSent, Quote
from app.services.ai_service import generate_daily_message
from app.config import settings
from app.utils.logger import setup_logger, sanitize_user_id

logger = setup_logger("winping_bot")


async def send_daily_reminders(bot: Bot) -> None:
    """
    Send daily reminders to Telegram users.

    Runs every hour, checks which users need reminders based on:
    - Their timezone
    - Their preferred_reminder_time
    - Whether they've already received a reminder today

    Args:
        bot: Telegram Bot instance to send messages
    """
    now_utc = datetime.utcnow()
    logger.info(f"Running daily reminder job check at {now_utc}")

    sent_count = 0
    error_count = 0

    async with AsyncSessionLocal() as session:
        # Get all active users with Telegram IDs
        result = await session.execute(
            select(User).where(
                User.is_active.is_(True),
                User.telegram_id.isnot(None)
            )
        )
        users = result.scalars().all()
        logger.info(f"Found {len(users)} active users with Telegram IDs")

        for user in users:
            try:
                # Skip if user doesn't have telegram_id
                if not user.telegram_id:
                    continue

                # Get user's timezone
                try:
                    tz = ZoneInfo(user.timezone)
                except Exception:
                    tz = ZoneInfo("America/New_York")  # Default fallback

                # Convert current time to user's timezone
                local_now = now_utc.replace(tzinfo=ZoneInfo("UTC")).astimezone(tz)

                # Check if current time matches user's preferred time exactly
                # Job runs every minute, so we check for exact hour:minute match
                preferred = user.preferred_reminder_time

                # Only send if both hour AND minute match exactly
                if local_now.hour != preferred.hour or local_now.minute != preferred.minute:
                    # Not the right time for this user
                    continue

                # Check if already sent today (avoid duplicates)
                start_of_day = local_now.replace(hour=0, minute=0, second=0, microsecond=0)
                end_of_day = start_of_day + timedelta(days=1)

                # Convert to UTC for database query
                start_utc = start_of_day.astimezone(ZoneInfo("UTC")).replace(tzinfo=None)
                end_utc = end_of_day.astimezone(ZoneInfo("UTC")).replace(tzinfo=None)

                sent_result = await session.execute(
                    select(MessageSent)
                    .where(MessageSent.user_id == user.id)
                    .where(MessageSent.trigger_type == "daily")
                    .where(MessageSent.sent_at >= start_utc)
                    .where(MessageSent.sent_at < end_utc)
                )
                already_sent_today = sent_result.scalar_one_or_none()

                if already_sent_today:
                    # Already sent today, skip
                    logger.info(f"Skipping {sanitize_user_id(user.id)}: already received reminder today at {already_sent_today.sent_at}")
                    continue

                # Get random wins (1-3 recent wins)
                wins_result = await session.execute(
                    select(Win)
                    .where(Win.user_id == user.id)
                    .order_by(func.random())
                    .limit(3)
                )
                wins = wins_result.scalars().all()

                if not wins:
                    # User has no wins yet, skip reminder
                    logger.info(f"Skipping {sanitize_user_id(user.id)}: no wins logged yet")
                    continue

                logger.info(f"Preparing reminder for {sanitize_user_id(user.id)} at {local_now}")

                # Generate message based on user's format preference
                if user.reminder_format == "win_quote":
                    # Win + Quote format (like /spiral)
                    win = wins[0]  # Use first win
                    win_date = win.created_at.strftime("%b %d, %Y")
                    win_content = win.polished_content or win.raw_content

                    # Get random quote
                    quote_result = await session.execute(
                        select(Quote).order_by(func.random()).limit(1)
                    )
                    quote = quote_result.scalar_one_or_none()

                    message_parts = ["🌟 DAILY REMINDER\n"]
                    message_parts.append(f"{win_date}")
                    message_parts.append(f"{win_content}\n")
                    if quote:
                        message_parts.append(f"{quote.quote_text}")

                    message = "\n".join(message_parts)
                else:
                    # AI-Generated format (default)
                    win_texts = [w.polished_content or w.raw_content for w in wins]
                    message = generate_daily_message(win_texts, user.message_tone)

                # Send message via Telegram
                await bot.send_message(
                    chat_id=user.telegram_id,
                    text=message
                )

                # Log to database
                message_sent = MessageSent(
                    user_id=user.id,
                    message_text=message,
                    trigger_type="daily",
                    sent_at=datetime.utcnow(),
                    delivery_status="sent"
                )
                session.add(message_sent)
                await session.commit()

                sent_count += 1
                logger.info(f"Daily reminder sent to {sanitize_user_id(user.id)} (format: {user.reminder_format})")

            except Exception as e:
                # Log error but continue with other users
                error_count += 1
                logger.error(
                    f"Error sending reminder to {sanitize_user_id(user.id)}: {e}",
                    exc_info=True
                )
                continue

    logger.info(f"Daily reminder job complete: {sent_count} sent, {error_count} errors")
