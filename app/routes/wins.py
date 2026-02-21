from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models import Win
from app.services.auth_helpers import get_current_user
from app.services.content_service import sanitize_win_content

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    session: AsyncSession = Depends(get_session),
    user=Depends(get_current_user),
):
    result = await session.execute(
        select(Win).where(Win.user_id == user.id).order_by(Win.created_at.desc()).limit(10)
    )
    wins = result.scalars().all()

    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "wins": wins, "user": user, "total_wins": len(wins)},
    )


@router.get("/wins/new", response_class=HTMLResponse)
async def new_win(request: Request, user=Depends(get_current_user)):
    return templates.TemplateResponse("add_win.html", {"request": request})


@router.post("/wins")
async def create_win(
    request: Request,
    content: str = Form(...),
    category: Optional[str] = Form(default=None),
    session: AsyncSession = Depends(get_session),
    user=Depends(get_current_user),
):
    validation = sanitize_win_content(content)
    if not validation["valid"]:
        return templates.TemplateResponse(
            "add_win.html",
            {"request": request, "error": validation["error"]},
            status_code=400,
        )

    win = Win(
        user_id=user.id,
        raw_content=validation["content"],
        win_category=category or None,
    )
    session.add(win)
    await session.commit()

    return RedirectResponse(url="/dashboard", status_code=303)
