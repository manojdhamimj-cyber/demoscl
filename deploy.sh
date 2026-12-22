#!/bin/bash
# 🚀 cPanel One-Command Deploy Script for school_cms

set -e

echo "=========================================="
echo "🚀 Starting cPanel Deployment..."
echo "=========================================="

APP_DIR="/home/masterju/avn_app"
VENV_DIR="/home/masterju/virtualenv/avn_app/3.11"

cd "$APP_DIR"

# 1. Reset local generated files to avoid git pull conflicts
git checkout passenger_wsgi.py 2>/dev/null || true

# 2. Pull latest code from GitHub
echo "📥 Pulling latest code from GitHub..."
git pull origin main

# 3. Activate virtual environment
if [ -d "$VENV_DIR" ]; then
    echo "🐍 Activating Virtual Environment..."
    source "$VENV_DIR/bin/activate"
else
    echo "❌ Virtual environment not found at $VENV_DIR"
    exit 1
fi

# 4. Install / Update dependencies
echo "📦 Installing Python requirements..."
pip install -r requirements.txt

# 5. Run database migrations
echo "🗄️ Running Django Database Migrations..."
python manage.py migrate --noinput

# 6. Collect static files
echo "🎨 Collecting Static Files..."
python manage.py collectstatic --noinput

# 7. Restart Passenger Application
echo "🔄 Restarting Application..."
mkdir -p tmp
touch tmp/restart.txt

echo "=========================================="
echo "✅ Deployment Completed Successfully!"
echo "=========================================="
