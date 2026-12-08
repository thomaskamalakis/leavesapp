# leavesapp — Staff Leave Management System

A Django web application for managing staff leave requests in a university
setting (Harokopio University of Athens). Employees submit leave requests
(regular, sick, parental, special, hourly, etc.), supervisors approve or
decline them, and HR staff manage employees, departments, holidays and
yearly leave limits. The user interface is in Greek.

This repository is a sanitized, public version of the production system,
provided as a starting point for **student theses**. It contains no real
data, credentials or certificates.

## Features

- Leave requests of several types with per-category yearly limits and
  carry-over from the previous year
- Two-level approval workflow (department supervisor and the level above)
- HR views: employees, children (for parental leave), departments,
  holidays, limit classes, statistics
- E-mail notifications (Gmail API; printed to the console in development)
- REST API with token authentication (`/api/`)
- Optional LDAP authentication and optional forwarding of leave events to
  an external HRMS over RabbitMQ/Celery

## Repository layout

```
.
├── code/leaves/            Django project
│   ├── leaves/             project settings and URLs
│   ├── leavesapp/          main app: models, views, forms, templates, static
│   ├── api/                REST API (Django REST Framework)
│   ├── mailer/             Gmail API mailer (credentials go in mailer/auth/)
│   ├── scripts/            django-extensions scripts (demo data, imports)
│   └── *.csv.init          reference data (leave types, limit classes)
├── nginx/                  nginx reverse proxy config (certs go in nginx/certs/)
├── Dockerfile
├── docker-compose.yaml     development: Django dev server + PostgreSQL
├── docker-compose-prod.yaml  production: gunicorn + PostgreSQL + nginx (HTTPS)
└── env.template            all configurable settings
```

## Quick start (local, no Docker)

Requires Python 3.11+. Without `POSTGRES_HOST` set, the app uses a local
SQLite database, and LDAP is disabled unless `AUTH_LDAP_SERVER_URI` is set.

```bash
cd code/leaves
python -m venv .venv
source .venv/bin/activate
# python-ldap needs system libraries (libldap2-dev, libsasl2-dev);
# if you do not need LDAP you can skip it:
grep -v ldap ../../requirements.txt | pip install -r /dev/stdin

python manage.py migrate
python manage.py runscript test_env     # creates demo users and departments
python manage.py runserver
```

Open <http://localhost:8000> and log in with one of the demo accounts
(all with password `hua123##`):

| Username | Role |
|----------|------|
| `admin`  | superuser, full HR |
| `hr`     | HR for one department |
| `darth`, `anakin`, `sheev` | employees |
| `solo`, `leia`, `yoda` | supervisors / approvers |

The Django admin is at <http://localhost:8000/admin>.

## Running with Docker

```bash
cp env.template .env        # then edit .env, at least POSTGRES_PASSWORD
docker compose up -d --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py runscript test_env
```

The app is served at <http://localhost:30081>.

For production use `docker-compose-prod.yaml`, set `DJANGO_DEBUG=False`, a
strong `DJANGO_SECRET_KEY`, your hostnames in `DJANGO_ALLOWED_HOSTS` /
`DJANGO_CSRF_TRUSTED_ORIGINS`, place `leaves.crt` and `leaves.key` in
`nginx/certs/`, and run `python manage.py collectstatic` inside the web
container.

## Configuration

All settings are read from environment variables (see `env.template`):

| Variable | Purpose |
|----------|---------|
| `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` | core Django settings |
| `POSTGRES_*` | PostgreSQL connection (SQLite is used if `POSTGRES_HOST` is unset) |
| `DEBUG_EMAIL`, `SEND_EMAIL_NOTIFICATIONS`, `EMAIL_FROM`, `GMAIL_*` | e-mail notifications via the Gmail API |
| `AUTH_LDAP_*` | optional LDAP login |
| `HRMS_BROKER_URL` | optional RabbitMQ broker for HRMS integration |
| `PLATFORM_URL` | public URL used in notification e-mails |

To send real e-mails, create an OAuth client in Google Cloud, save its JSON
as `code/leaves/mailer/auth/credentials.json`, and set `DEBUG_EMAIL=False`
and `SEND_EMAIL_NOTIFICATIONS=True`. The first send opens a browser to
authorize and stores `token.json` next to it.

## REST API

```bash
# obtain a token
curl -X POST -d "username=admin&password=hua123##" http://localhost:8000/api/auth/
# query leaves
curl -H "Authorization: Token <token>" \
     "http://localhost:8000/api/leaves/?usernames=darth&from_date=2025-01-01&to_date=2025-12-31"
```

See `code/leaves/api/api_example.py` for a Python example.

## Notes for students

- **Never commit secrets** (`.env`, certificates, OAuth tokens) or real
  personal data. The `.gitignore` already excludes the usual suspects.
- The import scripts in `scripts/` (`import_emp.py`, `import_leaves*.py`,
  ...) show how the production database was populated from CSV exports;
  those CSV files are not included.
- Create new migrations with `python manage.py makemigrations` after
  changing models, and commit them.

## License

Released under the [MIT License](LICENSE).
