from __future__ import annotations

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import func, select

from app.database import AsyncSessionLocal
from app.models import MessageSent, User, UserSettings, Win
from app.services.ai_service import generate_daily_message
from app.services.sms_service import SMSService

scheduler = AsyncIOScheduler()


async def send_daily_reminders() -> None:
    now_utc = datetime.now(timezone.utc)

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.is_active.is_(True)))
        users = result.scalars().all()

        for user in users:
            if not user.phone_verified:
                continue

            try:
                tz = ZoneInfo(user.timezone)
            except Exception:
                tz = ZoneInfo("America/New_York")

            local_now = now_utc.astimezone(tz)
            preferred = user.preferred_reminder_time
            if local_now.hour != preferred.hour or local_now.minute != preferred.minute:
                continue

            settings_result = await session.execute(
                select(UserSettings).where(UserSettings.user_id == user.id)
            )
            user_settings = settings_result.scalar_one_or_none()
            if user_settings and not user_settings.daily_reminder_enabled:
                continue

            max_daily = user_settings.max_daily_messages if user_settings else 1

            start_local = local_now.replace(hour=0, minute=0, second=0, microsecond=0)
            end_local = start_local + timedelta(days=1)
            start_utc = start_local.astimezone(timezone.utc)
            end_utc = end_local.astimezone(timezone.utc)

            sent_result = await session.execute(
                select(MessageSent)
                .where(MessageSent.user_id == user.id)
                .where(MessageSent.trigger_type == "daily")
                .where(MessageSent.sent_at >= start_utc)
                .where(MessageSent.sent_at < end_utc)
            )
            if len(sent_result.scalars().all()) >= max_daily:
                continue

            wins_result = await session.execute(
                select(Win)
                .where(Win.user_id == user.id)
                .order_by(func.random())
                .limit(3)
            )
            wins = wins_result.scalars().all()
            if not wins:
                continue

            win_texts = [w.polished_content or w.raw_content for w in wins]
            message = generate_daily_message(win_texts, user.message_tone)

            sms_result = SMSService.send_sms(user.phone_number, message)
            if sms_result.get("success"):
                session.add(
                    MessageSent(
                        user_id=user.id,
                        message_text=message,
                        trigger_type="daily",
                        twilio_sid=sms_result.get("sid"),
                        delivery_status="sent",
                    )
                )
                await session.commit()


def start_scheduler() -> None:
    if not scheduler.running:
        scheduler.add_job(send_daily_reminders, "cron", minute="*")
        scheduler.start()
