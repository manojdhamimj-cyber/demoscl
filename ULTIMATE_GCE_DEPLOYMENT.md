# 🚀 Ultimate GCE Deployment Guide (Django + Postgres + Nginx + Cloudflare)

This guide provides a standardized, repeatable process for deploying any Django project to a Google Compute Engine (GCE) instance while using Cloudflare for DNS and SSL.

---

## Phase 1: GCE Instance & Security
1. **Firewall Rules**: In Google Cloud Console, ensure your instance allows:
   - `HTTP` (port 80)
   - `HTTPS` (port 443)
   - `SSH` (port 22)
2. **SSH into Instance**:
   - Use the `gcloud compute ssh` command or the SSH button in the GCP console.

---

## Phase 2: Link GitHub & Pull Code
Since your project is likely private, use an SSH Deploy Key.

1. **Generate SSH Key on GCE**:
   ```bash
   ssh-keygen -t ed25519 -C "your-email@example.com"
   # Press Enter for defaults. Do not set a passphrase.
   ```
2. **Add to GitHub**:
   - Copy the key: `cat ~/.ssh/id_ed25519.pub`
   - Go to your GitHub Repo -> **Settings** -> **Deploy keys** -> **Add deploy key**.
   - Paste the key and give it a title (e.g., "GCE Production").
3. **Clone the Repo**:
   ```bash
   sudo mkdir -p /var/www/
   sudo chown $USER:$USER /var/www/
   cd /var/www/
   git clone git@github.com:yourusername/yourrepo.git school_cms
   cd school_cms
   ```

---

## Phase 3: PostgreSQL Setup (Terminal Only)
1. **Install Postgres**: `sudo apt update && sudo apt install postgresql postgresql-contrib libpq-dev -y`
2. **Create Database**:
   ```bash
   sudo -u postgres psql
   ```
   *Inside psql:*
   ```sql
   CREATE DATABASE school_cms;
   CREATE USER cms_user WITH PASSWORD 'choose_a_strong_password';
   ALTER ROLE cms_user SET client_encoding TO 'utf8';
   ALTER ROLE cms_user SET default_transaction_isolation TO 'read committed';
   ALTER ROLE cms_user SET timezone TO 'Asia/Kathmandu';
   GRANT ALL PRIVILEGES ON DATABASE school_cms TO cms_user;
   \q
   ```

---

## Phase 4: Application Deployment
You can use the automated script created earlier:
```bash
chmod +x scripts/setup_prod.sh
./scripts/setup_prod.sh
```
*Manual fallback (if script isn't used):*
1. Create `venv`, install `requirements.txt`.
2. Create `.env` with `DATABASE_URL`, `SECRET_KEY`, `ALLOWED_HOSTS`.
3. Run `python manage.py migrate` and `python manage.py collectstatic`.
4. Setup Gunicorn systemd service.
5. Setup Nginx site configuration.

---

## Phase 5: Cloudflare Integration (DNS & SSL)
Cloudflare acts as your proxy and provides the SSL.

1. **DNS Settings**:
   - In Cloudflare, add an **A Record**:
     - Name: `@` (or your subdomain like `school`)
     - Value: `YOUR_GCE_EXTERNAL_IP`
     - Proxy Status: **Proxied** (Orange cloud).
2. **SSL/TLS Mode**:
   - Go to **SSL/TLS** -> **Overview**.
   - Set mode to **Full** or **Full (Strict)**.
3. **Origin Certificate (Recommended over Certbot)**:
   - Instead of let'sencrypt, you can use Cloudflare Origin Certificates for maximum security.
   - Cloudflare Dashboard -> **SSL/TLS** -> **Origin Server** -> **Create Certificate**.
   - Copy the Cert and Private Key to your server (e.g., `/etc/ssl/certs/cloudflare.crt` and `/etc/ssl/private/cloudflare.key`).
   - Update your Nginx config to use these files on port 443.

---

## Phase 6: Future Project Migration Checklist
To reuse this for other projects:
- [ ] Rename the directory in Phase 2.
- [ ] Update the Database name and user in Phase 3.
- [ ] Update the Gunicorn service name and paths in `/etc/systemd/system/`.
- [ ] Update the Nginx `server_name` in `/etc/nginx/sites-available/`.

---

## Important Maintenance Commands
- **Restart App**: `sudo systemctl restart gunicorn`
- **View Logs**: `sudo journalctl -u gunicorn -f`
- **Check Nginx Status**: `sudo systemctl status nginx`
- **Domain**: `avnss.edu.np`
- **Database Backup**: `pg_dump -U cms_user school_cms > backup.sql`
