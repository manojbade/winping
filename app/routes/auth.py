from __future__ import annotations

from datetime import datetime, timedelta
import secrets

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models import User
from app.config import settings
from app.services.phone_service import validate_phone_number
from app.services.sms_service import SMSService

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})


@router.get("/signup", response_class=HTMLResponse)
async def signup_form(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})


@router.post("/auth/signup")
async def signup(
    request: Request,
    phone_number: str = Form(...),
    session: AsyncSession = Depends(get_session),
):
    validation = validate_phone_number(phone_number)
    if not validation["valid"]:
        return templates.TemplateResponse(
            "signup.html",
            {"request": request, "error": validation["error"]},
            status_code=400,
        )

    phone = validation["phone"]
    code = f"{secrets.randbelow(1000000):06d}"
    expires_at = datetime.utcnow() + timedelta(minutes=10)

    result = await session.execute(select(User).where(User.phone_number == phone))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(phone_number=phone)
        session.add(user)

    user.verification_code = code
    user.verification_expires_at = expires_at

    await session.commit()

    sms_result = SMSService.send_sms(phone, f"Your WinPing code is {code}")
    if not sms_result.get("success"):
        error_msg = "Failed to send SMS. Please try again."
        if settings.DEBUG and sms_result.get("error"):
            error_msg = f"{error_msg} ({sms_result['error']})"
        return templates.TemplateResponse(
            "signup.html",
            {
                "request": request,
                "error": error_msg,
            },
            status_code=500,
        )

    context = {"request": request, "phone_number": phone}
    if settings.DEBUG:
        context["debug_code"] = code
    return templates.TemplateResponse("verify.html", context)


@router.post("/auth/verify")
async def verify(
    request: Request,
    phone_number: str = Form(...),
    code: str = Form(...),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(select(User).where(User.phone_number == phone_number))
    user = result.scalar_one_or_none()

    if user is None or user.verification_code != code:
        return templates.TemplateResponse(
            "verify.html",
            {"request": request, "phone_number": phone_number, "error": "Invalid code"},
            status_code=400,
        )

    if not user.verification_expires_at or user.verification_expires_at < datetime.utcnow():
        return templates.TemplateResponse(
            "verify.html",
            {"request": request, "phone_number": phone_number, "error": "Code expired"},
            status_code=400,
        )

    user.phone_verified = True
    user.last_login_at = datetime.utcnow()
    user.verification_code = None
    user.verification_expires_at = None

    await session.commit()

    request.session["user_id"] = user.id
    return RedirectResponse(url="/dashboard", status_code=303)


@router.post("/auth/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)
