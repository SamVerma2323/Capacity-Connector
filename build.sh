#!/usr/bin/env bash
# Render Build Script — runs automatically on every deploy

set -o errexit  # Exit on error

echo "==> Installing dependencies..."
pip install -r requirements.txt

echo "==> Collecting static files..."
python manage.py collectstatic --noinput

echo "==> Running migrations..."
python manage.py migrate

echo "==> Seeding initial data (if empty)..."
python manage.py seed_data 2>/dev/null || echo "    (seed_data skipped or already seeded)"

echo "==> Build complete!"
