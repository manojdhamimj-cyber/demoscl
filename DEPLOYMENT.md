# Production Deployment Guide (GCE + PostgreSQL + Nginx + Gunicorn)

This guide outlines the steps to deploy the School CMS on a Google Compute Engine (GCE) instance using a local PostgreSQL database.

## 1. Server Preparation (Compute Engine)

Once you have your GCE instance (Ubuntu 22.04 LTS recommended) running, SSH into it and run the following:

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3-pip python3-venv nginx postgresql postgresql-contrib libpq-dev curl git
```

## 2. PostgreSQL Setup (Terminal Only)

Run these commands to set up the production database:

```bash
# Switch to postgres user
sudo -u postgres psql

# Inside the psql terminal:
CREATE DATABASE school_cms;
CREATE USER cms_user WITH PASSWORD 'your_secure_password';
ALTER ROLE cms_user SET client_encoding TO 'utf8';
ALTER ROLE cms_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE cms_user SET timezone TO 'Asia/Kathmandu';
GRANT ALL PRIVILEGES ON DATABASE school_cms TO cms_user;
\q
```

## 3. Application Setup

```bash
# Clone the repository
git clone <your-repo-url> /var/www/school_cms
cd /var/www/school_cms

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
pip install gunicorn
```

## 4. Environment Configuration

Create a `.env` file in `/var/www/school_cms/`:

```env
ENVIRONMENT=production
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=generate-a-random-secure-key
DATABASE_URL=postgresql://cms_user:your_secure_password@localhost/school_cms
ALLOWED_HOSTS=your_domain_or_ip,localhost
CSRF_TRUSTED_ORIGINS=https://your_domain,http://your_domain
```

## 5. Database Migration & Assets

```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

## 6. Gunicorn Setup (Systemd)

Create `/etc/systemd/system/gunicorn.service`:

```ini
[Unit]
Description=gunicorn daemon
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/school_cms
ExecStart=/var/www/school_cms/venv/bin/gunicorn \
          --access-logfile - \
          --workers 3 \
          --bind unix:/run/gunicorn.sock \
          project.wsgi:application

[Install]
WantedBy=multi-user.target
```

## 7. Nginx Setup

Create `/etc/nginx/sites-available/school_cms`:

```nginx
server {
    listen 80;
    server_name your_domain_or_ip;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        alias /var/www/school_cms/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, no-transform, max-age=2592000";
    }

    location /media/ {
        alias /var/www/school_cms/media/;
        expires 30d;
        add_header Cache-Control "public, no-transform, max-age=2592000";
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/run/gunicorn.sock;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/school_cms /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
sudo systemctl start gunicorn
sudo systemctl enable gunicorn
```

## 8. SSL (Certbot)
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your_domain
```
