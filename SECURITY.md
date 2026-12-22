# Security Best Practices for School CMS Production

To maintain a High Quality (HQ) security standard on your Google Compute Engine deployment:

## 1. Django Admin Protection
- **Change Admin Path**: In `project/urls.py`, consider changing `path('admin/', ...)` to something less obvious like `path('secret-management/', ...)`.
- **Two-Factor Authentication (2FA)**: Consider adding `django-otp` for admin login.

## 2. Server Level Security (GCE)
- **Firewall Rules**: Only open ports 80 (HTTP), 443 (HTTPS), and 22 (SSH).
- **SSH Keys**: Disable password authentication for SSH. Use SSH keys only.
- **Fail2Ban**: Install `fail2ban` to protect against brute-force attacks.
  ```bash
  sudo apt install fail2ban
  ```

## 3. Database Security
- **Postgres Local Only**: Ensure PostgreSQL is only listening on `localhost` (default). Do not open port 5432 to the public internet.
- **Least Privilege**: The `cms_user` should only have access to the `school_cms` database.

## 4. Application Security
- **Keep Dependencies Updated**: Regularly run `pip list --outdated` and update your packages.
- **Sensitive Data**: Never commit your `.env` file to version control (Git).
- **File Uploads**: Ensure `MEDIA_ROOT` is not executable by the web server.

## 5. Automated Security Checks
Run the following command in your production environment regularly:
```bash
python manage.py check --deploy
```

## 6. Logging & Monitoring
- Check Gunicorn and Nginx logs for suspicious activity:
  ```bash
  sudo tail -f /var/log/nginx/access.log
  sudo journalctl -u gunicorn -f
  ```
