"""Handler for /win command - Log wins"""
from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import User, Win
from app.services.content_service import sanitize_win_content
from app.utils.logger import setup_logger, sanitize_user_id, sanitize_content

logger = setup_logger("winping_bot")


async def win_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /win command - Log a new win"""
    telegram_user = update.effective_user

    if not telegram_user:
        return

    # Get win text from command arguments
    if not context.args:
        logger.warning(f"User {telegram_user.id} used /win without text")
        await update.message.reply_text(
            "❌ Please provide your win!\n\n"
            "**Usage:** /win <your achievement>\n"
            "**Example:** /win Deployed to Railway successfully!"
        )
        return

    win_text = " ".join(context.args)
    logger.info(f"User {telegram_user.id} using /win command: {sanitize_content(win_text)}")

    # Validate content
    validation = sanitize_win_content(win_text)
    if not validation["valid"]:
        logger.warning(f"User {telegram_user.id} /win validation failed: {validation['error']}")
        await update.message.reply_text(f"❌ {validation['error']}")
        return

    async with AsyncSessionLocal() as session:
        # Get user by telegram_id
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()

        if user is None:
            logger.error(f"User {telegram_user.id} not found in database for /win")
            await update.message.reply_text(
                "❌ User not found. Please use /start first."
            )
            return

        # Create win
        win = Win(
            user_id=user.id,
            raw_content=validation["content"],
            win_category=None,  # Can add category detection later
        )
        session.add(win)
        await session.commit()

        # Count total wins
        count_result = await session.execute(
            select(Win).where(Win.user_id == user.id)
        )
        total_wins = len(count_result.scalars().all())

        logger.info(f"{sanitize_user_id(user.id)} logged win (total: {total_wins})")

    await update.message.reply_text(
        f"✅ Win logged!\n\n"
        f"You've logged **{total_wins} wins** total. Keep going! 💪",
        parse_mode="Markdown"
    )
