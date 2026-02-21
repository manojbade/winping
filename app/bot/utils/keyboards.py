"""Inline keyboard builders for Telegram bot"""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def build_settings_keyboard() -> InlineKeyboardMarkup:
    """
    Build main settings menu keyboard.

    Returns:
        InlineKeyboardMarkup with settings options
    """
    keyboard = [
        [InlineKeyboardButton("⏰ Change Reminder Time", callback_data="settings_time")],
        [InlineKeyboardButton("🌍 Change Timezone", callback_data="settings_timezone")],
        [InlineKeyboardButton("🎭 Change Message Tone", callback_data="settings_tone")],
        [InlineKeyboardButton("📝 Change Message Format", callback_data="settings_format")],
        [InlineKeyboardButton("❌ Close", callback_data="settings_close")]
    ]
    return InlineKeyboardMarkup(keyboard)


def build_tone_keyboard() -> InlineKeyboardMarkup:
    """
    Build tone selection keyboard.

    Returns:
        InlineKeyboardMarkup with tone options
    """
    keyboard = [
        [InlineKeyboardButton("📊 Normal (Direct & Evidence-based)", callback_data="tone_normal")],
        [InlineKeyboardButton("🔮 Future Self", callback_data="tone_future_self")],
        [InlineKeyboardButton("👨‍🏫 Mentor", callback_data="tone_mentor")],
        [InlineKeyboardButton("👋 Friend", callback_data="tone_friend")],
        [InlineKeyboardButton("⚡ Power (Ruthless & Intense)", callback_data="tone_power")],
        [InlineKeyboardButton("« Back", callback_data="settings_back")]
    ]
    return InlineKeyboardMarkup(keyboard)


def build_timezone_keyboard() -> InlineKeyboardMarkup:
    """
    Build timezone selection keyboard (common US timezones).

    Returns:
        InlineKeyboardMarkup with timezone options
    """
    keyboard = [
        [InlineKeyboardButton("🌅 Eastern (ET)", callback_data="tz_America/New_York")],
        [InlineKeyboardButton("🏙️ Central (CT)", callback_data="tz_America/Chicago")],
        [InlineKeyboardButton("🏔️ Mountain (MT)", callback_data="tz_America/Denver")],
        [InlineKeyboardButton("🌊 Pacific (PT)", callback_data="tz_America/Los_Angeles")],
        [InlineKeyboardButton("🌏 India (IST)", callback_data="tz_Asia/Kolkata")],
        [InlineKeyboardButton("🇬🇧 London (GMT)", callback_data="tz_Europe/London")],
        [InlineKeyboardButton("« Back", callback_data="settings_back")]
    ]
    return InlineKeyboardMarkup(keyboard)


def build_time_keyboard() -> InlineKeyboardMarkup:
    """
    Build reminder time selection keyboard (all 24 hours).

    Returns:
        InlineKeyboardMarkup with time options
    """
    keyboard = [
        # Midnight - 3 AM
        [
            InlineKeyboardButton("12 AM", callback_data="time_00:00"),
            InlineKeyboardButton("1 AM", callback_data="time_01:00"),
            InlineKeyboardButton("2 AM", callback_data="time_02:00"),
            InlineKeyboardButton("3 AM", callback_data="time_03:00")
        ],
        # 4 AM - 7 AM
        [
            InlineKeyboardButton("4 AM", callback_data="time_04:00"),
            InlineKeyboardButton("5 AM", callback_data="time_05:00"),
            InlineKeyboardButton("6 AM", callback_data="time_06:00"),
            InlineKeyboardButton("7 AM", callback_data="time_07:00")
        ],
        # 8 AM - 11 AM
        [
            InlineKeyboardButton("8 AM", callback_data="time_08:00"),
            InlineKeyboardButton("9 AM", callback_data="time_09:00"),
            InlineKeyboardButton("10 AM", callback_data="time_10:00"),
            InlineKeyboardButton("11 AM", callback_data="time_11:00")
        ],
        # 12 PM - 3 PM
        [
            InlineKeyboardButton("12 PM", callback_data="time_12:00"),
            InlineKeyboardButton("1 PM", callback_data="time_13:00"),
            InlineKeyboardButton("2 PM", callback_data="time_14:00"),
            InlineKeyboardButton("3 PM", callback_data="time_15:00")
        ],
        # 4 PM - 7 PM
        [
            InlineKeyboardButton("4 PM", callback_data="time_16:00"),
            InlineKeyboardButton("5 PM", callback_data="time_17:00"),
            InlineKeyboardButton("6 PM", callback_data="time_18:00"),
            InlineKeyboardButton("7 PM", callback_data="time_19:00")
        ],
        # 8 PM - 11 PM
        [
            InlineKeyboardButton("8 PM", callback_data="time_20:00"),
            InlineKeyboardButton("9 PM", callback_data="time_21:00"),
            InlineKeyboardButton("10 PM", callback_data="time_22:00"),
            InlineKeyboardButton("11 PM", callback_data="time_23:00")
        ],
        [InlineKeyboardButton("« Back", callback_data="settings_back")]
    ]
    return InlineKeyboardMarkup(keyboard)


def build_format_keyboard() -> InlineKeyboardMarkup:
    """
    Build message format selection keyboard.

    Returns:
        InlineKeyboardMarkup with format options
    """
    keyboard = [
        [InlineKeyboardButton("🤖 AI-Generated Message", callback_data="format_ai")],
        [InlineKeyboardButton("📜 Win + Quote", callback_data="format_win_quote")],
        [InlineKeyboardButton("« Back", callback_data="settings_back")]
    ]
    return InlineKeyboardMarkup(keyboard)
