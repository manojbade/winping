"""Handler for /start command - User onboarding"""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import User


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command - Welcome and onboard new users"""
    telegram_user = update.effective_user

    if not telegram_user:
        return

    async with AsyncSessionLocal() as session:
        # Check if user exists by telegram_id
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if user is None:
            # Create new user
            user = User(
                telegram_id=telegram_user.id,
                telegram_username=telegram_user.username,
                telegram_first_name=telegram_user.first_name,
                phone_number=f"telegram_{telegram_user.id}",  # Placeholder since phone auth not needed
                phone_verified=True,  # Auto-verified for Telegram users
            )
            session.add(user)
            await session.commit()

            welcome_msg = (
                f"👋 Welcome to WinPing, {telegram_user.first_name}!\n\n"
                "🌟 WHAT IS WINPING?\n"
                "Ever feel like an imposter? Forget your wins when stressed?\n\n"
                "WinPing helps you:\n"
                "• Log your achievements (big or small)\n"
                "• Get daily reminders of your wins\n"
                "• Hit SPIRAL button when anxious (instant motivation)\n\n"
                "Your wins remind you: you've done hard things before.\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                "QUICK START:\n\n"
                "📝 /win - Log an achievement\n"
                "🌀 /spiral - Emergency motivation\n"
                "📋 /list - See your wins\n"
                "✏️ /edit - Edit a win\n"
                "🗑️ /delete - Delete a win\n"
                "⚙️ /settings - Customize reminders\n"
                "❓ /help - Full guide\n\n"
                "Get started: /win Signed up for WinPing!"
            )
        else:
            # Existing user
            welcome_msg = (
                f"👋 Welcome back, {telegram_user.first_name}!\n\n"
                "Ready to log more wins? Use /win <your win>\n"
                "Need motivation? Use /spiral\n\n"
                "Type /help to see all commands."
            )

    await update.message.reply_text(welcome_msg)
