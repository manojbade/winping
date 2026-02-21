from __future__ import annotations

from app.config import settings

# Tone-specific prompts
TONE_PROMPTS = {
    "normal": """Generate a direct, evidence-based motivational message.
Use facts from the user's wins. No fluff. Keep it under 300 characters.""",

    "future_self": """Write from the perspective of the user's future self
looking back at their past achievements. Warm but not cheesy. Under 300 characters.""",

    "mentor": """Write as a wise mentor who has seen others succeed.
Provide perspective and reassurance based on patterns. Under 300 characters.""",

    "friend": """Write as a close friend who knows their struggles.
Casual, supportive, with occasional humor. Under 300 characters.""",

    "power": """Write like Frank Underwood - ruthless, intense, power-focused.
No sentiment. Only results matter. Weakness is a choice. Under 300 characters."""
}


def generate_daily_message(wins: list[str], tone: str = "normal") -> str:
    """
    Generate daily motivational message using Gemini AI.

    Args:
        wins: List of user's recent wins
        tone: Message tone (normal, future_self, mentor, friend, power)

    Returns:
        Generated message string
    """
    if not settings.GOOGLE_API_KEY:
        return "You're making progress. Keep going."

    try:
        import google.generativeai as genai

        genai.configure(api_key=settings.GOOGLE_API_KEY)
        model = genai.GenerativeModel("gemini-2.5-flash-lite")

        # Get tone-specific instruction
        tone_instruction = TONE_PROMPTS.get(tone, TONE_PROMPTS["normal"])

        # Build prompt
        wins_text = "\n".join([f"- {w}" for w in wins])
        prompt = f"""{tone_instruction}

User's recent wins:
{wins_text}

Generate a motivational message that:
- References specific wins
- Provides perspective during stress
- Feels personal and genuine
- Matches the tone specified above

Message:"""

        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as e:
        print(f"AI generation error: {e}")
        return "You're making progress. Keep going."
