# CityCare Hospital Management System (Django)

Modules: patients, doctors/departments, appointments (double-booking blocked), admissions & beds,
medical records (doctor-only), billing (auto room-charge invoice on discharge), pharmacy with low-stock
flags, dashboard, **live updates over WebSockets (Django Channels)**, and a REST API (DRF).

## Run it
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo          # demo users + sample data
python manage.py runserver          # Daphne serves HTTP + WebSockets
```
Open http://127.0.0.1:8000 — open two browser windows to see live bed/appointment toasts.

## Demo logins (password `hms12345`)
| User | Role | Can access |
|---|---|---|
| admin | Admin | everything + /admin/ |
| doctor | Doctor | patients, appointments, admissions, **medical records**, pharmacy (view) |
| reception | Receptionist | patients, appointments, admissions, billing |
| pharmacy | Pharmacist | pharmacy/inventory, patient list (view) |

Create more users in /admin/ and set their role under **Profiles**.

## PostgreSQL / MySQL
```bash
pip install psycopg2-binary
export DB_ENGINE=postgres DB_NAME=hms DB_USER=postgres DB_PASSWORD=secret DB_HOST=localhost
python manage.py migrate
```
(Use `DB_ENGINE=mysql` with `mysqlclient` for MySQL.)

## API
`/api/` (login required): patients, doctors, appointments, beds, admissions, medicines, invoices.

## Tests & backups
```bash
python manage.py test
./backup.sh
```

## Structure
`core/models.py` data · `core/views.py` pages + stats · `core/permissions.py` role rules (edit `ACCESS`)
· `core/signals.py` live events + bed sync · `core/consumers.py` WebSocket · `static/` CSS/JS/images.

## Before production
Set `SECRET_KEY`, `DEBUG=0`, `ALLOWED_HOSTS`; use PostgreSQL and `channels_redis`; serve static files (WhiteNoise/nginx).
