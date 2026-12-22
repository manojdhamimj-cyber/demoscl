#!/bin/bash
# 🚀 cPanel Deployment Helper Script for school_cms

set -e

echo "=========================================="
echo "🚀 Starting cPanel Automated Deployment..."
echo "=========================================="

APP_DIR="/home/masterju/avn_app"
VENV_DIR="/home/masterju/virtualenv/avn_app/3.11"

# 1. Activate virtual environment
if [ -d "$VENV_DIR" ]; then
    echo "🐍 Activating Virtual Environment..."
    source "$VENV_DIR/bin/activate"
else
    echo "❌ Virtual environment not found at $VENV_DIR"
    exit 1
fi

cd "$APP_DIR"

# 2. Install / Update dependencies
echo "📦 Installing / Updating Python requirements..."
pip install -r requirements.txt

# 3. Run database migrations
echo "🗄️ Running Django Database Migrations..."
python manage.py migrate --noinput

# 4. Collect static files
echo "🎨 Collecting Static Files..."
python manage.py collectstatic --noinput

# 5. Restart Passenger Application
echo "🔄 Restarting Application..."
mkdir -p tmp
touch tmp/restart.txt

echo "=========================================="
echo "✅ cPanel Deployment Completed Successfully!"
echo "=========================================="
