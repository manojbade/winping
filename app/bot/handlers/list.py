"""Handler for /list command - View recent wins"""
from __future__ import annotations

from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import User, Win


async def list_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /list command - Show user's recent wins"""
    telegram_user = update.effective_user

    if not telegram_user:
        return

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

        # Get recent wins (last 10)
        wins_result = await session.execute(
            select(Win)
            .where(Win.user_id == user.id)
            .order_by(Win.created_at.desc())
            .limit(10)
        )
        wins = wins_result.scalars().all()

        if not wins:
            await update.message.reply_text(
                "📝 No wins yet!\n\n"
                "Log your first win with:\n"
                "/win <your achievement>"
            )
            return

        # Format wins list
        message = "🏆 Your Recent Wins:\n\n"
        for i, win in enumerate(wins, 1):
            # Format date
            date_str = win.created_at.strftime("%b %d")
            content = win.polished_content or win.raw_content

            # Truncate long wins
            if len(content) > 80:
                content = content[:77] + "..."

            message += f"{i}. {date_str} - {content}\n"

        message += f"\n💪 Total wins: {len(wins)}"

    await update.message.reply_text(message)
