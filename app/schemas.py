from __future__ import annotations

from datetime import datetime, date, time
from typing import Optional
from pydantic import BaseModel, Field


class SignUpRequest(BaseModel):
    phone_number: str


class VerifyRequest(BaseModel):
    phone_number: str
    code: str


class WinCreate(BaseModel):
    raw_content: str = Field(..., min_length=10, max_length=1000)
    win_category: Optional[str] = None


class WinUpdate(BaseModel):
    raw_content: Optional[str] = Field(default=None, min_length=10, max_length=1000)
    win_category: Optional[str] = None


class WinOut(BaseModel):
    id: int
    raw_content: str
    polished_content: Optional[str]
    user_preferred_version: str
    win_category: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class MilestoneCreate(BaseModel):
    title: str
    milestone_date: date
    milestone_type: Optional[str] = None
    description: Optional[str] = None


class MilestoneOut(BaseModel):
    id: int
    title: str
    milestone_date: date
    milestone_type: Optional[str]
    description: Optional[str]

    class Config:
        from_attributes = True
