"""Edit win handler for Telegram bot"""
from __future__ import annotations

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import Win, User
from app.utils.logger import setup_logger, sanitize_user_id

logger = setup_logger("winping_bot")


async def edit_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Show list of wins for editing.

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

        # Get recent wins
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

        # Build keyboard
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
                    callback_data=f"edit_select_{win.id}"
                )
            ])

        keyboard.append([InlineKeyboardButton("❌ Cancel", callback_data="edit_cancel")])
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "✏️ SELECT WIN TO EDIT\n\n"
            "Choose a win to edit:",
            reply_markup=reply_markup
        )
        logger.info(f"User {sanitize_user_id(user.id)} opened edit menu")


async def handle_edit_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle new text for win being edited.
    Called when user sends a message and is in edit mode.

    Args:
        update: Telegram update
        context: Telegram context
    """
    # Check if user is in edit mode
    if "editing_win_id" not in context.user_data:
        return  # Not editing, ignore

    win_id = context.user_data["editing_win_id"]
    new_content = update.message.text.strip()

    # Validate
    if len(new_content) < 10:
        await update.message.reply_text(
            "❌ Win content must be at least 10 characters.\n\n"
            "Please send the new content:"
        )
        return

    if len(new_content) > 1000:
        await update.message.reply_text(
            "❌ Win content must be 1000 characters or less.\n\n"
            "Please send shorter content:"
        )
        return

    telegram_user = update.effective_user

    async with AsyncSessionLocal() as session:
        # Get user
        user_result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = user_result.scalar_one_or_none()

        if not user:
            await update.message.reply_text("❌ User not found.")
            del context.user_data["editing_win_id"]
            return

        # Get win and verify ownership
        win_result = await session.execute(
            select(Win).where(Win.id == win_id, Win.user_id == user.id)
        )
        win = win_result.scalar_one_or_none()

        if not win:
            await update.message.reply_text("❌ Win not found or doesn't belong to you.")
            del context.user_data["editing_win_id"]
            return

        # Update win
        old_content = win.polished_content or win.raw_content
        win.raw_content = new_content
        win.polished_content = new_content  # Keep it simple for now
        await session.commit()

        logger.info(f"User {sanitize_user_id(user.id)} edited win {win.id}")

        await update.message.reply_text(
            "✅ Win updated!\n\n"
            f"Old: {old_content[:100]}...\n\n"
            f"New: {new_content[:100]}..."
        )

        # Clear edit mode
        del context.user_data["editing_win_id"]
