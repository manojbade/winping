"""Handler for inline keyboard callbacks"""
from __future__ import annotations

from datetime import time as dt_time
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import User, Win
from app.bot.utils.keyboards import (
    build_settings_keyboard,
    build_tone_keyboard,
    build_timezone_keyboard,
    build_time_keyboard,
    build_format_keyboard
)
from app.utils.logger import setup_logger, sanitize_user_id

logger = setup_logger("winping_bot")


async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle all callback queries from inline keyboards.

    Routes to appropriate handler based on callback_data prefix.
    """
    query = update.callback_query
    await query.answer()  # Acknowledge the callback

    callback_data = query.data

    # Route to appropriate handler based on callback data
    if callback_data == "settings_close":
        await query.delete_message()
        return

    elif callback_data == "settings_back":
        await show_settings_menu(query)
        return

    elif callback_data == "settings_time":
        await show_time_options(query)
        return

    elif callback_data == "settings_timezone":
        await show_timezone_options(query)
        return

    elif callback_data == "settings_tone":
        await show_tone_options(query)
        return

    elif callback_data == "settings_format":
        await show_format_options(query)
        return

    elif callback_data.startswith("tone_"):
        await update_tone(query, callback_data)
        return

    elif callback_data.startswith("format_"):
        await update_format(query, callback_data)
        return

    elif callback_data.startswith("tz_"):
        await update_timezone(query, callback_data)
        return

    elif callback_data.startswith("time_"):
        await update_reminder_time(query, callback_data)
        return

    elif callback_data.startswith("delete_confirm_"):
        await handle_delete_confirm(query, callback_data, context)
        return

    elif callback_data == "delete_cancel":
        await query.delete_message()
        return

    elif callback_data.startswith("edit_select_"):
        await handle_edit_select(query, callback_data, context)
        return

    elif callback_data == "edit_cancel":
        await query.delete_message()
        return


async def show_settings_menu(query) -> None:
    """Show main settings menu."""
    telegram_user = query.from_user

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if not user:
            await query.edit_message_text("❌ User not found.")
            return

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

    keyboard = build_settings_keyboard()
    await query.edit_message_text(message, reply_markup=keyboard)


async def show_time_options(query) -> None:
    """Show time selection keyboard."""
    message = (
        "⏰ REMINDER TIME\n\n"
        "When should I send your daily reminder?\n"
        "Select a time:"
    )
    keyboard = build_time_keyboard()
    await query.edit_message_text(message, reply_markup=keyboard)


async def show_timezone_options(query) -> None:
    """Show timezone selection keyboard."""
    message = (
        "🌍 TIMEZONE\n\n"
        "Select your timezone:"
    )
    keyboard = build_timezone_keyboard()
    await query.edit_message_text(message, reply_markup=keyboard)


async def show_tone_options(query) -> None:
    """Show tone selection keyboard."""
    message = (
        "🎭 MESSAGE TONE\n\n"
        "How should I speak to you?\n\n"
        "• Normal: Direct, evidence-based\n"
        "• Future Self: Past-you perspective\n"
        "• Mentor: Experienced guide\n"
        "• Friend: Casual, supportive\n"
        "• Power: Ruthless, intense (Frank Underwood)\n\n"
        "Select your preferred tone:"
    )
    keyboard = build_tone_keyboard()
    await query.edit_message_text(message, reply_markup=keyboard)


async def update_tone(query, callback_data: str) -> None:
    """Update user's message tone preference."""
    telegram_user = query.from_user
    tone = callback_data.replace("tone_", "")

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if not user:
            await query.edit_message_text("❌ User not found.")
            return

        user.message_tone = tone
        await session.commit()

    tone_display = tone.replace("_", " ").title()
    await query.edit_message_text(
        f"✅ Message tone updated to: {tone_display}\n\n"
        "Your daily messages will now use this tone."
    )


async def update_timezone(query, callback_data: str) -> None:
    """Update user's timezone preference."""
    telegram_user = query.from_user
    timezone = callback_data.replace("tz_", "")

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if not user:
            await query.edit_message_text("❌ User not found.")
            return

        user.timezone = timezone
        await session.commit()

    await query.edit_message_text(
        f"✅ Timezone updated to: {timezone}\n\n"
        "Your daily reminders will be sent according to this timezone."
    )


async def update_reminder_time(query, callback_data: str) -> None:
    """Update user's reminder time preference."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from app.models import MessageSent

    telegram_user = query.from_user
    time_str = callback_data.replace("time_", "")

    # Parse time string (HH:MM format)
    hour, minute = map(int, time_str.split(":"))
    new_time = dt_time(hour, minute)

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if not user:
            await query.edit_message_text("❌ User not found.")
            return

        user.preferred_reminder_time = new_time

        # Clear today's daily reminder flag to allow new time to trigger
        # Get user's local today boundaries
        tz = ZoneInfo(user.timezone)
        local_now = datetime.utcnow().replace(tzinfo=ZoneInfo("UTC")).astimezone(tz)
        start_of_day = local_now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + __import__('datetime').timedelta(days=1)

        # Convert to UTC
        start_utc = start_of_day.astimezone(ZoneInfo("UTC")).replace(tzinfo=None)
        end_utc = end_of_day.astimezone(ZoneInfo("UTC")).replace(tzinfo=None)

        # Delete today's daily reminder record
        await session.execute(
            __import__('sqlalchemy').delete(MessageSent).where(
                MessageSent.user_id == user.id,
                MessageSent.trigger_type == "daily",
                MessageSent.sent_at >= start_utc,
                MessageSent.sent_at < end_utc
            )
        )

        await session.commit()

        logger.info(f"User {sanitize_user_id(user.id)} changed time to {new_time}, cleared today's send flag")

    time_display = new_time.strftime("%I:%M %p")
    await query.edit_message_text(
        f"✅ Reminder time updated to: {time_display}\n\n"
        "You'll receive your daily message at this time (in your timezone).\n\n"
        "Note: Today's previous reminder was cleared - you'll get a new one at this time!"
    )


async def show_format_options(query) -> None:
    """Show message format selection keyboard."""
    message = (
        "📝 MESSAGE FORMAT\n\n"
        "Choose your daily reminder format:\n\n"
        "• AI-Generated: Personalized message based on your wins\n"
        "• Win + Quote: Your actual win + Frank Underwood quote\n\n"
        "Select your preferred format:"
    )
    keyboard = build_format_keyboard()
    await query.edit_message_text(message, reply_markup=keyboard)


async def update_format(query, callback_data: str) -> None:
    """Update user's message format preference."""
    telegram_user = query.from_user
    format_type = callback_data.replace("format_", "")

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if not user:
            await query.edit_message_text("❌ User not found.")
            return

        user.reminder_format = format_type
        await session.commit()

    format_display = "AI-Generated" if format_type == "ai" else "Win + Quote"
    await query.edit_message_text(
        f"✅ Message format updated to: {format_display}\n\n"
        "Your daily reminders will use this format."
    )


async def handle_delete_confirm(query, callback_data: str, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle win deletion confirmation."""
    telegram_user = query.from_user
    win_id = int(callback_data.replace("delete_confirm_", ""))

    async with AsyncSessionLocal() as session:
        # Get user
        user_result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = user_result.scalar_one_or_none()

        if not user:
            await query.edit_message_text("❌ User not found.")
            return

        # Get win and verify ownership
        win_result = await session.execute(
            select(Win).where(Win.id == win_id, Win.user_id == user.id)
        )
        win = win_result.scalar_one_or_none()

        if not win:
            await query.edit_message_text("❌ Win not found or doesn't belong to you.")
            return

        # Delete the win
        win_content = win.polished_content or win.raw_content
        await session.delete(win)
        await session.commit()

        logger.info(f"User {sanitize_user_id(user.id)} deleted win {win_id}")

        await query.edit_message_text(
            f"🗑️ Win deleted:\n\n{win_content[:100]}...\n\n"
            "This action cannot be undone."
        )


async def handle_edit_select(query, callback_data: str, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle win selection for editing."""
    telegram_user = query.from_user
    win_id = int(callback_data.replace("edit_select_", ""))

    async with AsyncSessionLocal() as session:
        # Get user
        user_result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = user_result.scalar_one_or_none()

        if not user:
            await query.edit_message_text("❌ User not found.")
            return

        # Get win and verify ownership
        win_result = await session.execute(
            select(Win).where(Win.id == win_id, Win.user_id == user.id)
        )
        win = win_result.scalar_one_or_none()

        if not win:
            await query.edit_message_text("❌ Win not found or doesn't belong to you.")
            return

        # Store win_id in user context for editing
        context.user_data["editing_win_id"] = win_id

        win_content = win.polished_content or win.raw_content
        await query.edit_message_text(
            f"✏️ EDITING WIN\n\n"
            f"Current content:\n{win_content}\n\n"
            "Send the new content for this win (10-1000 characters):"
        )

        logger.info(f"User {sanitize_user_id(user.id)} started editing win {win_id}")
