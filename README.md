# Fine Art Academy — Django Website

A Django site for an art academy, with public pages (home, about, courses, gallery, contact) and an admin dashboard for managing content, courses, gallery, leads, students, and testimonials.

## Requirements

- Python 3.11+
- pip

## Setup

1. **Clone the repo**

   ```bash
   git clone https://github.com/kapish97/websitePrifa.git
   cd websitePrifa
   ```

2. **Create and activate a virtual environment**

   Windows (PowerShell):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   macOS/Linux:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Create a `.env` file in the project root (this file is gitignored):

   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True

   EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=
   EMAIL_HOST_PASSWORD=
   DEFAULT_FROM_EMAIL=noreply@artacademy.com
   ADMIN_EMAIL=admin@artacademy.com
   ```

   All values have safe defaults for local development except `SECRET_KEY`, which you should set to a unique value.

5. **Run migrations**

   ```bash
   python manage.py migrate
   ```

6. **Create a superuser** (for `/admin/` access)

   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**

   ```bash
   python manage.py runserver
   ```

   Visit `http://127.0.0.1:8000/` in your browser.

## Project structure

Note: the project contains two parallel copies of the app (root-level `artacademy/`, `main/`, `templates/`, `static/` and a duplicate set under `app/`). This duplication is intentional.

- `artacademy/` — Django project settings, URLs, WSGI/ASGI config
- `main/` — the primary Django app (models, views, admin, migrations)
- `templates/` — HTML templates (public pages + admin dashboard)
- `static/` — static assets (images)
- `manage.py` — Django management CLI entry point

## Notes

- The SQLite database (`db.sqlite3`), uploaded `media/`, and collected `staticfiles/` are gitignored and not tracked in version control.
- Run `python manage.py collectstatic` before deploying to production.

## Deployment (Railway + Cloudflare R2 + Namecheap domain)

The app is production-ready for [Railway](https://railway.app): it uses `gunicorn` as the WSGI server, `whitenoise` for static files, `dj-database-url` for a managed Postgres database, and `django-storages` for S3-compatible media storage (so uploaded images survive redeploys, since Railway's filesystem is ephemeral).

### 1. Create the Railway project

1. Sign up / log in at [railway.app](https://railway.app).
2. **New Project → Deploy from GitHub repo** → select `kapish97/websitePrifa`.
3. Railway auto-detects Python via the `Procfile` and `.python-version` in this repo.

### 2. Add a Postgres database

1. In the Railway project, **New → Database → Add PostgreSQL**.
2. Railway automatically injects a `DATABASE_URL` variable into your app service — no manual copying needed.

### 3. Set up Cloudflare R2 for media storage

1. Sign up / log in at [Cloudflare](https://dash.cloudflare.com), go to **R2** and create a bucket (e.g. `prifa-media`).
2. Create an **R2 API token** (Account API Tokens → Create) with read/write access to that bucket. Note the **Access Key ID**, **Secret Access Key**, and your **Account ID**.
3. Under the bucket's settings, enable public access (or connect a custom subdomain like `media.yourdomain.com`) so uploaded images are viewable.

### 4. Configure environment variables on Railway

In your Railway service → **Variables**, add:

Generate a production `SECRET_KEY` locally with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

```env
SECRET_KEY=<paste the generated value>
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com,<your-app>.up.railway.app
CSRF_TRUSTED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

AWS_STORAGE_BUCKET_NAME=prifa-media
AWS_ACCESS_KEY_ID=<R2 access key>
AWS_SECRET_ACCESS_KEY=<R2 secret key>
AWS_S3_ENDPOINT_URL=https://<account-id>.r2.cloudflarestorage.com
AWS_S3_REGION_NAME=auto
AWS_S3_CUSTOM_DOMAIN=<your R2 public bucket domain, if set up>

EMAIL_HOST_USER=<your email>
EMAIL_HOST_PASSWORD=<app password>
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
ADMIN_EMAIL=<the inbox that should receive lead notifications>
```

(`DATABASE_URL` is already set automatically by the Postgres plugin from step 2.)

### 5. First deploy — migrate data

In your Railway service → **Settings → Deploy**, set:
- **Pre-Deploy Command**: `python manage.py migrate --noinput && python manage.py collectstatic --noinput`
- **Custom Start Command**: `gunicorn artacademy.wsgi --bind 0.0.0.0:$PORT`

(Railway's Procfile parsing doesn't reliably treat `release:` as a pre-deploy hook the way Heroku does, so these are set explicitly in the dashboard instead — the `Procfile` only defines the `web:` process now.) After the first successful deploy, create a superuser by running (via Railway's shell/CLI):

```bash
railway run python manage.py createsuperuser
```

If you want your existing local courses/gallery/testimonials data on the new Postgres database, export it locally and load it on Railway:

```bash
# locally
python manage.py dumpdata main --indent 2 > data.json

# on Railway (via railway run, or a one-off shell)
railway run python manage.py loaddata data.json
```

### 6. Point your Namecheap domain at Railway

1. In Railway, go to your service → **Settings → Networking → Custom Domain**, add `yourdomain.com` (and `www.yourdomain.com`). Railway will show you a CNAME target (something like `xxxxx.up.railway.app`).
2. In Namecheap: **Domain List → Manage → Advanced DNS**, add:
   - A `CNAME` record: Host `www` → Value `<the Railway target>`
   - For the root domain (`yourdomain.com` with no `www`), Namecheap supports `ALIAS`/`CNAME` flattening at the apex — add an `ALIAS` (or `URL Redirect` to `www` if ALIAS isn't available) pointing to the same Railway target. Railway's docs show the exact record type for the apex domain.
3. DNS propagation can take a few minutes to a few hours. Railway automatically issues an SSL certificate once DNS resolves correctly.

### 7. Verify

Once DNS resolves, visit `https://yourdomain.com` and confirm the site loads over HTTPS, the admin login works, and image uploads via the admin dashboard land in the R2 bucket (visit `/admin/courses/` and add a test image).
