from __future__ import annotations

from fastapi import APIRouter

router = APIRouter()


@router.get("/admin")
async def admin_home():
    return {"status": "ok"}
