"""Seed additional Frank Underwood and Stoic quotes"""
import asyncio
from app.database import engine
from sqlalchemy import text

QUOTES = [
    # Frank Underwood quotes (House of Cards)
    {
        "text": "There are two kinds of pain. The sort of pain that makes you strong, or useless pain. The sort of pain that's only suffering.",
        "author": "Frank Underwood",
        "category": "grit"
    },
    {
        "text": "Power is a lot like real estate. It's all about location, location, location. The closer you are to the source, the higher your property value.",
        "author": "Frank Underwood",
        "category": "power"
    },
    {
        "text": "Friends make the worst enemies.",
        "author": "Frank Underwood",
        "category": "power"
    },
    {
        "text": "I've always loathed the necessity of sleep. Like death, it puts even the most powerful men on their backs.",
        "author": "Frank Underwood",
        "category": "determination"
    },
    {
        "text": "The best thing about human beings is that they stack so neatly.",
        "author": "Frank Underwood",
        "category": "power"
    },
    {
        "text": "Proximity to power deludes some into thinking they wield it.",
        "author": "Frank Underwood",
        "category": "power"
    },
    {
        "text": "Generosity is its own form of power.",
        "author": "Frank Underwood",
        "category": "power"
    },
    {
        "text": "I'm not going to lie. I despise children. There, I've said it.",
        "author": "Frank Underwood",
        "category": "reality"
    },
    {
        "text": "From this moment on, you are a rock. You absorb nothing, you say nothing, and nothing breaks you.",
        "author": "Frank Underwood",
        "category": "resilience"
    },
    {
        "text": "A person's character isn't determined by how he or she enjoys victory, but rather how he or she endures defeat.",
        "author": "Frank Underwood",
        "category": "resilience"
    },
    # Marcus Aurelius (Stoic)
    {
        "text": "You have power over your mind - not outside events. Realize this, and you will find strength.",
        "author": "Marcus Aurelius",
        "category": "stoic"
    },
    {
        "text": "The best revenge is to be unlike him who performed the injury.",
        "author": "Marcus Aurelius",
        "category": "stoic"
    },
    {
        "text": "Very little is needed to make a happy life; it is all within yourself, in your way of thinking.",
        "author": "Marcus Aurelius",
        "category": "stoic"
    },
    {
        "text": "If you are distressed by anything external, the pain is not due to the thing itself, but to your estimate of it.",
        "author": "Marcus Aurelius",
        "category": "stoic"
    },
    # Seneca (Stoic)
    {
        "text": "We suffer more often in imagination than in reality.",
        "author": "Seneca",
        "category": "stoic"
    },
    {
        "text": "Luck is what happens when preparation meets opportunity.",
        "author": "Seneca",
        "category": "stoic"
    },
    {
        "text": "Difficulties strengthen the mind, as labor does the body.",
        "author": "Seneca",
        "category": "stoic"
    },
]

async def seed_quotes():
    """Insert quotes into database"""
    async with engine.begin() as conn:
        for quote in QUOTES:
            # Check if quote already exists
            result = await conn.execute(
                text("SELECT COUNT(*) FROM quotes WHERE quote_text = :text"),
                {"text": quote["text"]}
            )
            exists = result.scalar() > 0

            if not exists:
                await conn.execute(
                    text("""
                        INSERT INTO quotes (quote_text, author, category)
                        VALUES (:text, :author, :category)
                    """),
                    {
                        "text": quote["text"],
                        "author": quote["author"],
                        "category": quote["category"]
                    }
                )
                print(f"✅ Added: {quote['text'][:50]}... - {quote['author']}")
            else:
                print(f"⏭️  Skipped (exists): {quote['text'][:50]}...")

        # Count total quotes
        result = await conn.execute(text("SELECT COUNT(*) FROM quotes"))
        total = result.scalar()
        print(f"\n🎯 Total quotes in database: {total}")

if __name__ == "__main__":
    asyncio.run(seed_quotes())
