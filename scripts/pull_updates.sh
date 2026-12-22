#!/bin/bash

# Exit on error
set -e

REPO_DIR="/var/www/school_cms"

echo "🔄 Pulling latest updates from GitHub..."
cd "$REPO_DIR"

# Pull code
git pull origin main

# Update environment
source venv/bin/activate
pip install -r requirements.txt

# Database migrations
python manage.py migrate
python manage.py collectstatic --noinput

# Restart application
echo "♻️ Restarting Gunicorn..."
sudo systemctl restart gunicorn

echo "✅ Update complete!"
