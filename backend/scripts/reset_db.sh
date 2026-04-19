#!/bin/bash
# reset_db.sh — Drop, recreate, migrate, and seed the database
# Usage: ./scripts/reset_db.sh
set -e

echo "⚠  This will WIPE the database and re-seed from scratch."
read -p "   Continue? [y/N]: " confirm
[ "$confirm" = "y" ] || { echo "Aborted."; exit 0; }

echo ""
echo "→ Running migrations..."
alembic upgrade head

echo "→ Seeding data..."
python scripts/seed.py

echo ""
echo "✅ Done! Start the server with: uvicorn app.main:app --reload"
