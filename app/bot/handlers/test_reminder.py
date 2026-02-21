"""Test command to manually trigger a daily reminder"""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select, func

from app.database import AsyncSessionLocal
from app.models import User, Win, Quote
from app.services.ai_service import generate_daily_message


async def test_reminder_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Test command to manually trigger a daily reminder.

    This bypasses the scheduler and sends a reminder immediately.
    Useful for testing the reminder system without waiting.
    """
    telegram_user = update.effective_user

    if not telegram_user:
        return

    async with AsyncSessionLocal() as session:
        # Get user
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if not user:
            await update.message.reply_text("❌ User not found. Use /start first.")
            return

        # Get random wins
        wins_result = await session.execute(
            select(Win)
            .where(Win.user_id == user.id)
            .order_by(func.random())
            .limit(3)
        )
        wins = wins_result.scalars().all()

        if not wins:
            await update.message.reply_text(
                "📝 You need to log some wins first!\n\n"
                "Use /win to add your achievements."
            )
            return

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
            format_info = f"format: win_quote"
        else:
            # AI-Generated format (default)
            win_texts = [w.polished_content or w.raw_content for w in wins]
            message = generate_daily_message(win_texts, user.message_tone)
            format_info = f"tone: {user.message_tone}, format: ai"

        # Send test reminder
        await update.message.reply_text(
            f"🧪 TEST REMINDER ({format_info})\n\n"
            f"{message}\n\n"
            "---\n"
            "This is how your daily reminder will look!"
        )
