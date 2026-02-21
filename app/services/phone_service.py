from __future__ import annotations

import phonenumbers


def validate_phone_number(phone: str) -> dict:
    try:
        parsed = phonenumbers.parse(phone, "US")
        if not phonenumbers.is_valid_number(parsed):
            return {"valid": False, "error": "Invalid phone number"}
        formatted = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        return {"valid": True, "phone": formatted}
    except Exception as exc:
        return {"valid": False, "error": str(exc)}
