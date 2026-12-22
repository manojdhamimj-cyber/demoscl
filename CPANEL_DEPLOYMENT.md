# 🚀 cPanel Deployment Guide (Python App + Apache + MySQL/SQLite)

This guide walks you through deploying your School CMS on cPanel using the **Setup Python App** feature.

---

## 1. Setup Python App in cPanel

1. Log into your **cPanel Dashboard**.
2. Scroll down to **Software** -> Click **Setup Python App**.
3. Click **Create Application**:
   * **Python Version:** Select `3.9`, `3.10`, or `3.11`.
   * **Application Root:** Enter `school_cms` (or folder path).
   * **Application URL:** Select your domain (e.g., `avnss.edu.np` or leave root `/`).
   * **Application Startup File:** Enter `passenger_wsgi.py`.
   * **Application Entry Point:** Enter `application`.
4. Click **Create**.

---

## 2. Upload Project Files

1. Open **cPanel File Manager** or use **FTP / Git Version Control**.
2. Upload the project files into your application root folder (e.g., `/home/username/school_cms`).
3. Ensure `.htaccess` and `passenger_wsgi.py` are present in the root directory.

---

## 3. Install Dependencies & Set Environment Variables

1. Go back to **Setup Python App** in cPanel.
2. At the top of the page, copy the command to enter the virtual environment (e.g.):
   ```bash
   source /home/username/virtualenv/school_cms/3.10/bin/activate && cd /home/username/school_cms
   ```
3. Open **Terminal** in cPanel (or SSH) and paste that command.
4. Install packages:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

---

## 4. Environment Variables (`.env`)

Create a `.env` file inside your project root (`/home/username/school_cms/.env`):

```env
ENVIRONMENT=production
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=your-long-random-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
CSRF_TRUSTED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
STATIC_URL=/static/
MEDIA_URL=/media/
```

> [!SECURITY NOTE]
> Our root `.htaccess` file automatically blocks any public web access to `.env`, `.git`, and `db.sqlite3` files.

---

## 5. Run Migrations & Collect Static Assets

Inside the cPanel Terminal / SSH (with virtualenv active):

```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

---

## 6. Restart Application

1. In cPanel -> **Setup Python App**, click **Restart Application** (or `touch tmp/restart.txt`).
2. Visit your domain in browser!
