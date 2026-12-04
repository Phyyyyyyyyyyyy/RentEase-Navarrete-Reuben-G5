#!/usr/bin/env bash
# Render build script (Settings > Build Command: ./build.sh).
# Runs on every deploy. Every step is safe to repeat.
set -o errexit

pip install -r requirements.txt

# Copy CSS, images, and Django admin files into staticfiles/ for WhiteNoise.
python manage.py collectstatic --no-input

# Apply migrations to the hosted Supabase database (also re-applies the RLS lockdown).
python manage.py migrate --no-input

# Test accounts (one per role) and sample data. Existing records are skipped.
python manage.py seed_demo_users
python manage.py seed_demo_properties
