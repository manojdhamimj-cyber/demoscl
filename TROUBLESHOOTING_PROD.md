# 🛠️ Production Troubleshooting & Resolution Guide

This document summarizes the issues encountered during the update to enable **Staff Uploads** and **Push Notifications** on the GCE instance and how they were resolved.

---

## 1. Staff Upload Feature (Bulk Import)
**Issue:** The "Import" button was missing, and later, the site crashed with a `ModuleNotFoundError`.
*   **Cause 1:** The `StaffResource` and `ImportExportModelAdmin` code had been removed/modified.
*   **Cause 2:** `django-unfold` required a specific version update to include the `import_export` contrib module.
*   **Resolution:**
    *   Restored `StaffResource` and `CourseResource` in `cms/admin.py`.
    *   Updated `admin.py` with a **fail-safe import** that falls back to standard libraries if the Unfold integration is missing.
    *   **Server Fix:** `pip install --upgrade django-unfold django-import-export`

---

## 2. Push Notifications
**Issue:** Notifications were not enabling, and the bell icon was non-functional.
*   **Cause:** Missing VAPID keys in the production `.env` file and missing Service Worker registration in `base.html`.
*   **Resolution:**
    *   Restored the Service Worker registration script in `cms/templates/cms/base.html`.
    *   **Server Fix:** Added `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`, and `VAPID_ADMIN_EMAIL` to the server's `.env` file.

---

## 3. Site Down (502 Bad Gateway / 521 Web Server Down)
**Issue:** The site became inaccessible after pulling new code.
*   **Cause 1 (Socket Permission):** Gunicorn failed to create the `/run/gunicorn.sock` file due to permission restrictions.
*   **Cause 2 (Nginx Mismatch):** Nginx was looking for Port 8001 while Gunicorn was trying to use a socket.
*   **Cause 3 (Cloudflare SSL):** A "Flexible" vs "Full" SSL mismatch caused a redirect loop.
*   **Resolution:**
    *   Switched Gunicorn and Nginx to communicate via **Port 8001** (`127.0.0.1:8001`) to avoid socket permission issues.
    *   Updated Nginx with `listen 80 default_server;` to ensure it catches all Cloudflare requests.
    *   Set `SECURE_SSL_REDIRECT = False` in `settings.py` to allow Cloudflare to handle SSL termination.

---

## 4. "Bad Request: Contradictory Scheme Headers"
**Issue:** Browser showed a 400 error with "Contradictory scheme headers."
*   **Cause:** Both Nginx and Django/Cloudflare were trying to set the protocol (HTTP vs HTTPS) headers, causing a clash.
*   **Resolution:**
    *   Commented out `SECURE_PROXY_SSL_HEADER` in `settings.py`.
    *   Cleaned the Nginx configuration to remove redundant `proxy_set_header` lines that were duplicating the `Host` value.

---

## 5. "DisallowedHost: avnss.edu.np,avnss.edu.np"
**Issue:** The domain was appearing twice in the request header.
*   **Cause:** Nginx was adding a Host header that Cloudflare had already provided.
*   **Resolution:**
    *   Specific Nginx update: Ensured only one `proxy_set_header Host $host;` was active and checked `/etc/nginx/proxy_params`.

---

## 🚀 Quick Recovery Commands

If the site ever goes down again after a pull, run these in order:

### 1. Re-sync Dependencies
```bash
source venv/bin/activate
pip install -r requirements.txt
python manage.py collectstatic --noinput
```

### 2. Check Service Status
```bash
sudo systemctl status gunicorn
sudo systemctl status nginx
```

### 3. View Error Logs
```bash
# Application errors
sudo journalctl -u gunicorn --no-pager -n 50

# Connection errors
sudo tail -n 20 /var/log/nginx/error.log
```

### 4. Fix ALLOWED_HOSTS
```bash
# If you get a DisallowedHost error, run this to reset the .env cleanly:
sed -i '/ALLOWED_HOSTS/d' /var/www/school_cms/.env
echo "ALLOWED_HOSTS=avnss.edu.np,www.avnss.edu.np,35.192.7.185,127.0.0.1" >> /var/www/school_cms/.env
sudo systemctl restart gunicorn
```
