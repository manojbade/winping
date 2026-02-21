"""Handler for /spiral command - Emergency motivation"""
from __future__ import annotations

from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select, func

from app.database import AsyncSessionLocal
from app.models import User, Win, Quote, MessageSent
from app.bot.utils.rate_limit import check_rate_limit, format_time_remaining
from app.config import settings
from app.utils.logger import setup_logger, sanitize_user_id

logger = setup_logger("winping_bot")


async def spiral_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /spiral command - Emergency motivation.

    Sends user a random win from their history + a motivational quote
    to help them regain perspective when spiraling.

    Rate limited to 5 requests per hour to prevent abuse.
    """
    telegram_user = update.effective_user

    if not telegram_user:
        return

    logger.info(f"User {telegram_user.id} triggered /spiral command")

    async with AsyncSessionLocal() as session:
        # Get user by telegram_id
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if user is None:
            await update.message.reply_text(
                "❌ User not found. Please use /start first."
            )
            return

        # Check rate limit (5 per hour)
        allowed, remaining, reset_at = await check_rate_limit(
            session=session,
            user_id=user.id,
            action_type="spiral_request",
            max_count=settings.MAX_SPIRAL_REQUESTS_PER_HOUR,
            window_hours=1
        )

        if not allowed:
            logger.warning(f"{sanitize_user_id(user.id)} rate limited on /spiral (reset: {reset_at})")
            time_str = format_time_remaining(reset_at)
            await update.message.reply_text(
                f"⏳ You've reached your hourly limit for /spiral.\n\n"
                f"You can use it again in {time_str}.\n\n"
                f"Take a deep breath. This feeling is temporary. 💙"
            )
            return

        # Get random win from user's history
        wins_result = await session.execute(
            select(Win)
            .where(Win.user_id == user.id)
            .order_by(func.random())
            .limit(1)
        )
        win = wins_result.scalar_one_or_none()

        if win is None:
            # User has no wins yet
            await update.message.reply_text(
                "📝 You haven't logged any wins yet.\n\n"
                "Log your first win with /win <your achievement>\n\n"
                "Even small progress counts. What did you accomplish recently?"
            )
            return

        # Get random quote
        quotes_result = await session.execute(
            select(Quote).order_by(func.random()).limit(1)
        )
        quote = quotes_result.scalar_one_or_none()

        # Format the spiral message
        win_content = win.polished_content or win.raw_content
        win_date = win.created_at.strftime("%b %d, %Y")

        message_parts = ["🌀 SPIRAL\n"]

        # Add the win with date
        message_parts.append(f"{win_date}")
        message_parts.append(f"{win_content}\n")

        # Add the quote if available (no attribution)
        if quote:
            message_parts.append(f"{quote.quote_text}\n")

        # Add grounding message
        message_parts.append("You've handled harder things.")
        message_parts.append("This spiral is temporary.")
        message_parts.append(f"Text /spiral anytime (you have {remaining} left this hour).")

        message = "\n".join(message_parts)

        # Log this message to database
        message_sent = MessageSent(
            user_id=user.id,
            message_text=message,
            trigger_type="spiral",
            sent_at=datetime.utcnow(),
            delivery_status="sent"
        )
        session.add(message_sent)
        await session.commit()

        logger.info(f"{sanitize_user_id(user.id)} sent /spiral message (remaining: {remaining})")

    # Send the message (no markdown to avoid parsing errors)
    await update.message.reply_text(message)
