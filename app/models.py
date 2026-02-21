from __future__ import annotations

from datetime import datetime, date, time
from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    Time,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    phone_number = Column(String(20), unique=True, nullable=False)
    phone_verified = Column(Boolean, default=False)
    verification_code = Column(String(6), nullable=True)
    verification_expires_at = Column(DateTime, nullable=True)

    # Telegram fields
    telegram_id = Column(BigInteger, unique=True, nullable=True)
    telegram_username = Column(String(100), nullable=True)
    telegram_first_name = Column(String(100), nullable=True)

    timezone = Column(String(50), default="America/New_York")
    preferred_reminder_time = Column(Time, default=time(8, 0))
    message_tone = Column(String(20), default="normal")
    reminder_format = Column(String(20), default="ai")  # "ai" or "win_quote"
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)

    wins = relationship("Win", back_populates="user", cascade="all, delete-orphan")
    milestones = relationship("Milestone", back_populates="user", cascade="all, delete-orphan")
    settings = relationship("UserSettings", back_populates="user", uselist=False, cascade="all, delete-orphan")


class Win(Base):
    __tablename__ = "wins"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    raw_content = Column(Text, nullable=False)
    polished_content = Column(Text, nullable=True)
    user_preferred_version = Column(String(10), default="raw")
    win_category = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="wins")


class Quote(Base):
    __tablename__ = "quotes"

    id = Column(Integer, primary_key=True)
    quote_text = Column(Text, nullable=False)
    author = Column(String(100), default="Frank Underwood")
    category = Column(String(50), default="grit")
    created_at = Column(DateTime, default=datetime.utcnow)


class Milestone(Base):
    __tablename__ = "milestones"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    milestone_type = Column(String(50), nullable=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    milestone_date = Column(Date, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="milestones")


class MessageSent(Base):
    __tablename__ = "messages_sent"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    message_text = Column(Text, nullable=False)
    trigger_type = Column(String(20), nullable=False)
    sent_at = Column(DateTime, default=datetime.utcnow)
    twilio_sid = Column(String(100), nullable=True)
    delivery_status = Column(String(20), default="pending")


class InboundMessage(Base):
    __tablename__ = "inbound_messages"

    id = Column(Integer, primary_key=True)
    phone_number = Column(String(20), nullable=False)
    message_body = Column(Text, nullable=False)
    received_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)
    response_sent = Column(Boolean, default=False)


class AICleaningRequest(Base):
    __tablename__ = "ai_cleaning_requests"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    win_id = Column(Integer, ForeignKey("wins.id", ondelete="CASCADE"), nullable=False)
    original_text = Column(Text, nullable=False)
    cleaned_text = Column(Text, nullable=False)
    iteration_number = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    quote_preference = Column(String(50), default="frank_underwood")
    enable_milestones = Column(Boolean, default=True)
    daily_reminder_enabled = Column(Boolean, default=True)
    spiral_button_enabled = Column(Boolean, default=True)
    max_daily_messages = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="settings")


class RateLimit(Base):
    __tablename__ = "rate_limits"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    action_type = Column(String(50), nullable=False)
    action_count = Column(Integer, default=1)
    window_start = Column(DateTime, default=datetime.utcnow)


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    feedback_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
