"""Delete win handler for Telegram bot"""
from __future__ import annotations

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import Win, User
from app.utils.logger import setup_logger, sanitize_user_id

logger = setup_logger("winping_bot")


async def delete_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Show list of wins for deletion.

    Args:
        update: Telegram update
        context: Telegram context
    """
    telegram_user = update.effective_user

    async with AsyncSessionLocal() as session:
        # Get user
        user_result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = user_result.scalar_one_or_none()

        if not user:
            await update.message.reply_text(
                "❌ You need to /start first before managing wins."
            )
            return

        wins_result = await session.execute(
            select(Win)
            .where(Win.user_id == user.id)
            .order_by(Win.created_at.desc())
            .limit(10)
        )
        wins = wins_result.scalars().all()

        if not wins:
            await update.message.reply_text(
                "📭 You don't have any wins yet.\n\n"
                "Log your first win with /win <your achievement>"
            )
            return

        # Build keyboard with win options
        keyboard = []
        for i, win in enumerate(wins, 1):
            win_date = win.created_at.strftime("%b %d")
            win_preview = (win.polished_content or win.raw_content)[:50]
            if len(win.polished_content or win.raw_content) > 50:
                win_preview += "..."

            button_text = f"{i}. {win_date}: {win_preview}"
            keyboard.append([
                InlineKeyboardButton(
                    button_text,
                    callback_data=f"delete_confirm_{win.id}"
                )
            ])

        keyboard.append([InlineKeyboardButton("❌ Cancel", callback_data="delete_cancel")])
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "🗑️ SELECT WIN TO DELETE\n\n"
            "Choose a win to delete (this cannot be undone):",
            reply_markup=reply_markup
        )
        logger.info(f"User {sanitize_user_id(user.id)} opened delete menu")
