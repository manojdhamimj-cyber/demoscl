#!/bin/bash

# Exit on error
set -e

echo "🚀 Starting School CMS Production Setup..."

# 1. Update and install system dependencies
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv nginx postgresql postgresql-contrib libpq-dev curl git

# 2. Setup PostgreSQL
echo "🐘 Setting up PostgreSQL..."
PG_PASSWORD=$(openssl rand -base64 12)
sudo -u postgres psql -c "CREATE DATABASE school_cms;"
sudo -u postgres psql -c "CREATE USER cms_user WITH PASSWORD '$PG_PASSWORD';"
sudo -u postgres psql -c "ALTER ROLE cms_user SET client_encoding TO 'utf8';"
sudo -u postgres psql -c "ALTER ROLE cms_user SET default_transaction_isolation TO 'read committed';"
sudo -u postgres psql -c "ALTER ROLE cms_user SET timezone TO 'Asia/Kathmandu';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE school_cms TO cms_user;"

# 3. App setup
echo "📂 Configuring Application..."
REPO_DIR="/var/www/school_cms"
if [ ! -d "$REPO_DIR" ]; then
    sudo mkdir -p "$REPO_DIR"
    sudo chown $USER:$USER "$REPO_DIR"
fi

# 4. Virtual Environment
cd "$REPO_DIR"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# 5. Environment Variables
echo "🔑 Generating .env file..."
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))")
cat <<EOF > .env
ENVIRONMENT=production
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=$SECRET_KEY
DATABASE_URL=postgresql://cms_user:$PG_PASSWORD@localhost/school_cms
ALLOWED_HOSTS=avnss.edu.np,www.avnss.edu.np,127.0.0.1
CSRF_TRUSTED_ORIGINS=https://avnss.edu.np,https://www.avnss.edu.np
STATIC_URL=/static/
MEDIA_URL=/media/

# Push Notifications (VAPID)
VAPID_PUBLIC_KEY=BLuyG02KxF9YDaQOqu-RBWy5ANhi4pJpOSc7CB2emRzWnwj4d28gqMRhhT5ZD55GG-M8IBzvy6wRz7xLFAX-7BE
VAPID_PRIVATE_KEY=DHe03jyQxUg190xv5Ahry5YnnEKcArpokDwyPWMbBn8
VAPID_ADMIN_EMAIL=admin@avnschool.edu.np
EOF

# 6. Django Commands
python manage.py migrate
python manage.py collectstatic --noinput

# 7. Systemd Service setup
echo "⚙️ Setting up Gunicorn systemd service..."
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

# 8. Nginx Setup
echo "🌐 Setting up Nginx..."
cat <<EOF | sudo tee /etc/nginx/sites-available/school_cms
server {
    listen 80;
    server_name avnss.edu.np www.avnss.edu.np;
    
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

sudo ln -sf /etc/nginx/sites-available/school_cms /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
sudo systemctl start gunicorn
sudo systemctl enable gunicorn

echo "✅ Production environment setup complete!"
echo "⚠️  PostgreSQL Password for cms_user is: $PG_PASSWORD"
echo "👉 Please update ALLOWED_HOSTS in .env with your actual domain name."
