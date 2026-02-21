import asyncio
from pathlib import Path
import sys

import asyncpg

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from app.config import settings  # noqa: E402


def split_sql(script: str) -> list[str]:
    statements = []
    buff = []
    for line in script.splitlines():
        stripped = line.strip()
        if stripped.startswith("--") or stripped == "":
            continue
        buff.append(line)
        if stripped.endswith(";"):
            statements.append("\n".join(buff))
            buff = []
    if buff:
        statements.append("\n".join(buff))
    return statements


async def main():
    sql_path = Path(__file__).resolve().parents[1] / "migrations" / "init.sql"
    script = sql_path.read_text()
    statements = split_sql(script)

    conn = await asyncpg.connect(settings.DATABASE_URL)
    try:
        for stmt in statements:
            await conn.execute(stmt)
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(main())
