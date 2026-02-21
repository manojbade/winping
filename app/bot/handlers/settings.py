"""Handler for /settings command - User preferences"""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import User
from app.bot.utils.keyboards import build_settings_keyboard


async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /settings command - Show and modify user preferences.

    Displays current settings and provides inline buttons to change them.
    """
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

        # Format current settings
        reminder_time = user.preferred_reminder_time.strftime("%I:%M %p")
        timezone = user.timezone
        tone = user.message_tone.replace("_", " ").title()
        format_display = "AI-Generated" if user.reminder_format == "ai" else "Win + Quote"

        message = (
            "⚙️ SETTINGS\n\n"
            f"Reminder Time: {reminder_time}\n"
            f"Timezone: {timezone}\n"
            f"Message Tone: {tone}\n"
            f"Message Format: {format_display}\n\n"
            "Select an option to change:"
        )

    # Send message with inline keyboard
    keyboard = build_settings_keyboard()
    await update.message.reply_text(message, reply_markup=keyboard)
