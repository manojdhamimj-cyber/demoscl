#!/bin/bash

# --- CONFIGURATION ---
DOMAIN="avnss.edu.np"
DB_NAME="school_cms"
DB_USER="cms_user"
DB_PASS="db$pgaurab"
REPO_DIR="/var/www/school_cms"

# Exit on error
set -e

echo "🚀 Starting High-Quality Production Deployment for $DOMAIN..."

# 1. Ensure we are in the right directory
if [ ! -d "$REPO_DIR" ]; then
    echo "❌ Error: $REPO_DIR not found. Please clone your repo first."
    exit 1
fi
cd "$REPO_DIR"

# 2. Setup Virtual Environment
echo "📦 Setting up Python environment..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn psycopg2-binary dj-database-url python-dotenv

# 3. Create .env file
echo "🔑 Creating production .env file..."
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))")
cat <<EOF > .env
ENVIRONMENT=production
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=$SECRET_KEY
DATABASE_URL=postgresql://$DB_USER:$DB_PASS@localhost/$DB_NAME
ALLOWED_HOSTS=$DOMAIN,www.$DOMAIN
CSRF_TRUSTED_ORIGINS=https://$DOMAIN,https://www.$DOMAIN
STATIC_URL=/static/
MEDIA_URL=/media/
EOF

# 4. Django Operations
echo "⚙️  Running migrations and collecting static files..."
python manage.py migrate
python manage.py collectstatic --noinput

# 5. Gunicorn Service
echo "⚙️  Configuring Gunicorn service..."
cat <<EOF | sudo tee /etc/systemd/system/gunicorn.service
[Unit]
Description=gunicorn daemon
After=network.target

[Service]
User=$USER
Group=www-data
WorkingDirectory=$REPO_DIR
ExecStart=$REPO_DIR/venv/bin/gunicorn \
          --access-logfile - \
          --workers 3 \
          --bind unix:/run/gunicorn.sock \
          project.wsgi:application

[Install]
WantedBy=multi-user.target
EOF

# 6. Nginx Config
echo "🌐 Configuring Nginx..."
cat <<EOF | sudo tee /etc/nginx/sites-available/school_cms
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;
    
    client_max_body_size 100M;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        root $REPO_DIR;
        expires 30d;
        add_header Cache-Control "public, no-transform, max-age=2592000";
    }

    location /media/ {
        root $REPO_DIR;
        expires 30d;
        add_header Cache-Control "public, no-transform, max-age=2592000";
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/run/gunicorn.sock;
    }
}
EOF

# 7. Enable and Restart
echo "🔄 Restarting services..."
sudo ln -sf /etc/nginx/sites-available/school_cms /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl daemon-reload
sudo systemctl restart gunicorn
sudo systemctl enable gunicorn
sudo systemctl restart nginx

echo "✅ DEPLOYMENT COMPLETE!"
echo "👉 Your site should be live at: https://$DOMAIN"
echo "👉 Create admin user now: source venv/bin/activate && python manage.py createsuperuser"
