from __future__ import annotations


def sanitize_win_content(content: str) -> dict:
    cleaned = " ".join(content.split())
    if len(cleaned) < 10:
        return {"valid": False, "error": "Win too short (min 10 chars)"}
    if len(cleaned) > 1000:
        return {"valid": False, "error": "Win too long (max 1000 chars)"}
    return {"valid": True, "content": cleaned}
