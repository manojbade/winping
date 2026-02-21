"""Feedback handlers for WinPing bot"""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select, desc

from app.database import AsyncSessionLocal
from app.models import User, Feedback
from app.utils.logger import setup_logger, sanitize_user_id

logger = setup_logger("winping_bot")

# Admin user ID (mannu)
ADMIN_USER_ID = 2


async def feedback_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /feedback command - allows users to submit feedback.

    Usage: /feedback <your feedback text>
    """
    telegram_user = update.effective_user

    # Get feedback text from command arguments
    if not context.args:
        await update.message.reply_text(
            "📝 SUBMIT FEEDBACK\n\n"
            "Usage: /feedback <your feedback>\n\n"
            "Example:\n"
            "/feedback Love the daily reminders! The Power tone is amazing.\n\n"
            "Your feedback helps make WinPing better!"
        )
        return

    feedback_text = " ".join(context.args)

    # Validate feedback length
    if len(feedback_text) < 10:
        await update.message.reply_text(
            "❌ Feedback too short!\n\n"
            "Please provide at least 10 characters."
        )
        return

    if len(feedback_text) > 1000:
        await update.message.reply_text(
            "❌ Feedback too long!\n\n"
            "Please keep it under 1000 characters."
        )
        return

    async with AsyncSessionLocal() as session:
        # Get user from database
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if not user:
            await update.message.reply_text(
                "❌ User not found. Please use /start first."
            )
            return

        # Save feedback to database
        feedback = Feedback(
            user_id=user.id,
            feedback_text=feedback_text
        )
        session.add(feedback)
        await session.commit()

        logger.info(f"Feedback submitted by user {sanitize_user_id(user.id)}")

        await update.message.reply_text(
            "✅ Thank you for your feedback!\n\n"
            "Your input helps us improve WinPing. 🙏"
        )


async def viewfeedback_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /viewfeedback command - allows admin to view all feedback.

    Admin only (user ID 2).
    """
    telegram_user = update.effective_user

    async with AsyncSessionLocal() as session:
        # Get user from database
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if not user:
            await update.message.reply_text(
                "❌ User not found. Please use /start first."
            )
            return

        # Check if user is admin
        if user.id != ADMIN_USER_ID:
            await update.message.reply_text(
                "❌ This command is only available to admins."
            )
            logger.warning(f"Non-admin user {sanitize_user_id(user.id)} tried to access /viewfeedback")
            return

        # Get all feedback, most recent first
        feedback_result = await session.execute(
            select(Feedback, User)
            .join(User, Feedback.user_id == User.id)
            .order_by(desc(Feedback.created_at))
            .limit(50)  # Show last 50 feedback entries
        )
        feedbacks = feedback_result.all()

        if not feedbacks:
            await update.message.reply_text(
                "📝 FEEDBACK\n\n"
                "No feedback received yet."
            )
            return

        # Format feedback messages
        message_parts = ["📝 USER FEEDBACK (Last 50)\n"]

        for feedback, feedback_user in feedbacks:
            date_str = feedback.created_at.strftime("%b %d, %Y %H:%M")
            user_name = feedback_user.telegram_first_name or feedback_user.telegram_username or f"User {feedback_user.id}"

            message_parts.append(
                f"\n[{date_str}] {user_name}:\n"
                f"{feedback.feedback_text}\n"
            )

        # Join all parts
        full_message = "".join(message_parts)

        # Split into chunks if too long (Telegram has 4096 char limit)
        max_length = 4000
        if len(full_message) <= max_length:
            await update.message.reply_text(full_message)
        else:
            # Split into multiple messages
            chunks = []
            current_chunk = "📝 USER FEEDBACK (Last 50)\n"

            for feedback, feedback_user in feedbacks:
                date_str = feedback.created_at.strftime("%b %d, %Y %H:%M")
                user_name = feedback_user.telegram_first_name or feedback_user.telegram_username or f"User {feedback_user.id}"

                entry = (
                    f"\n[{date_str}] {user_name}:\n"
                    f"{feedback.feedback_text}\n"
                )

                if len(current_chunk) + len(entry) > max_length:
                    chunks.append(current_chunk)
                    current_chunk = entry
                else:
                    current_chunk += entry

            # Add last chunk
            if current_chunk:
                chunks.append(current_chunk)

            # Send all chunks
            for chunk in chunks:
                await update.message.reply_text(chunk)

        logger.info(f"Admin {sanitize_user_id(user.id)} viewed feedback ({len(feedbacks)} entries)")
