from __future__ import annotations

from fastapi import APIRouter, Request
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal
from app.models import InboundMessage, MessageSent, Quote, User, Win
from app.services.sms_service import SMSService

router = APIRouter()


@router.post("/sms/webhook")
async def sms_webhook(request: Request):
    data = await request.json()

    try:
        phone = data["data"]["payload"]["from"]["phone_number"]
        message = data["data"]["payload"]["text"]
    except Exception:
        return {"status": "ignored"}

    async with AsyncSessionLocal() as session:
        inbound = InboundMessage(phone_number=phone, message_body=message)
        session.add(inbound)
        await session.commit()

        if message.strip().upper() == "SPIRAL":
            await handle_spiral_request(session, phone)

    return {"status": "ok"}


async def handle_spiral_request(session: AsyncSession, phone_number: str) -> None:
    user_result = await session.execute(select(User).where(User.phone_number == phone_number))
    user = user_result.scalar_one_or_none()
    if user is None:
        return

    win_result = await session.execute(
        select(Win).where(Win.user_id == user.id).order_by(func.random()).limit(1)
    )
    win = win_result.scalar_one_or_none()

    quote_result = await session.execute(select(Quote).order_by(func.random()).limit(1))
    quote = quote_result.scalar_one_or_none()

    if not win:
        return

    quote_text = f"\n\nQUOTE:\n\"{quote.quote_text}\"\n- {quote.author}" if quote else ""
    message = f"YOUR WIN:\n{win.raw_content}{quote_text}\n\nYou've handled harder things. This spiral is temporary."

    sms_result = SMSService.send_sms(phone_number, message)
    if sms_result.get("success"):
        session.add(
            MessageSent(
                user_id=user.id,
                message_text=message,
                trigger_type="spiral",
                twilio_sid=sms_result.get("sid"),
                delivery_status="sent",
            )
        )
        await session.commit()
