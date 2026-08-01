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
