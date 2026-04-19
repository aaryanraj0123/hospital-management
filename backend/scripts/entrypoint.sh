#!/bin/bash
set -e
echo "Running Alembic migrations..."
alembic upgrade head

# Auto-seed if database is empty (first deploy)
USER_COUNT=$(python3 -c "
import asyncio, os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

async def count():
    url = os.getenv('DATABASE_URL','')
    if url.startswith('postgres://'): url = url.replace('postgres://','postgresql+asyncpg://',1)
    elif url.startswith('postgresql://') and 'asyncpg' not in url: url = url.replace('postgresql://','postgresql+asyncpg://',1)
    engine = create_async_engine(url)
    async with engine.connect() as c:
        r = await c.execute(text('SELECT COUNT(*) FROM users'))
        print(r.scalar_one())
    await engine.dispose()

asyncio.run(count())
" 2>/dev/null || echo "0")

if [ "$USER_COUNT" = "0" ] && [ "$SEED_ON_START" = "true" ]; then
    echo "Database is empty — running seed script..."
    python scripts/seed.py
fi

echo "Starting uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
