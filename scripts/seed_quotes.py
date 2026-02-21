import asyncio
from pathlib import Path
import sys

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from app.config import settings  # noqa: E402

QUOTES = [
    ("The road to power is paved with hypocrisy and casualties. Never regret.", "Frank Underwood", "power"),
    ("For those of us climbing to the top of the food chain, there can be no mercy.", "Frank Underwood", "determination"),
    ("The nature of promises is that they remain immune to changing circumstances.", "Frank Underwood", "grit"),
    ("There is no solace above or below. Only us - small, solitary, striving, battling one another.", "Frank Underwood", "resilience"),
    ("You are entitled to nothing.", "Frank Underwood", "reality"),
]


async def seed_quotes():
    engine = create_async_engine(settings.database_url_async)
    async with engine.begin() as conn:
        for quote_text, author, category in QUOTES:
            await conn.execute(
                text(
                    "INSERT INTO quotes (quote_text, author, category) VALUES (:q, :a, :c)"
                ),
                {"q": quote_text, "a": author, "c": category},
            )


if __name__ == "__main__":
    asyncio.run(seed_quotes())
