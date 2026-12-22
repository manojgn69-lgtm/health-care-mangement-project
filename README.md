Here is a complete, GitHub-ready README.md tailored to your codebase (including the hms/ directory layout, features, role permissions, demo logins, API endpoints, and setup steps):

markdown
CityCare Hospital Management System (HMS)

A full-stack Hospital Management System built with Django 5, Django Channels (Daphne), and Django REST Framework. It provides role-based dashboards, patient and appointment management, ward/bed occupancy tracking, electronic medical records, pharmacy inventory alerts, automated room-charge billing, real-time WebSocket notifications, and a REST API.

Features
Role-Based Access Control (RBAC) & Self-Registration
Four roles: Admin, Doctor, Receptionist, and Pharmacist (plus self-registration for non-admin roles at /register/).
Dashboard & Live Metrics
Real-time overview of today's appointments, total patients, free/total beds, active admissions, low-stock medicines, unpaid invoices, and total revenue (/, /stats/).
Live Real-Time Updates (WebSockets)
Powered by Django Channels & Daphne (/ws/updates/), pushing live notifications for appointment bookings/status changes, bed availability updates, low-stock alerts, and invoice updates.
Patient Management
Patient registration, search, CRUD operations, and a unified patient detail view (/patients/<id>/) aggregating appointments, admissions, invoices, and medical records.
Doctors & Departments
Doctor profiles linked to departments, specializations, consultation fees, and daily availability windows.
Appointment Scheduling
Validates doctor working hours and automatically blocks double-booking for the same doctor, date, and time slot, with one-click cancellation.
Admissions, Wards & Bed Tracking
Real-time bed grid (/beds/) with automatic bed occupancy synchronization on admission and discharge.
Discharging a patient automatically frees the bed and generates a room-charge invoice based on stay duration and ward daily charge.
Medical Records
Doctor-managed clinical visits with diagnosis, prescriptions, and clinical notes (viewable by doctors and receptionists; editable by doctors and admins).
Pharmacy Inventory
Track medicine stock, reorder levels, unit prices, expiry dates, and automatic low-stock alerts.
Billing & Invoices
Create and manage patient invoices (unpaid / paid) with one-click mark-as-paid support.
REST API
Authenticated DRF endpoints under /api/ for all core resources.
Tech Stack
Backend: Python, Django (>=5.0,<6.0)
Real-Time / ASGI: Django Channels (>=4.0), Daphne (>=4.0)
API: Django REST Framework (>=3.15)
Database: SQLite (default for development), PostgreSQL or MySQL (configurable via environment variables)
Project Structure
text
hms/
├── config/
│   ├── asgi.py          # ASGI + Channels WebSocket routing
│   ├── settings.py      # Project settings (DB, Channels, DRF, Auth)
│   ├── urls.py          # Root URL configuration
│   └── wsgi.py
├── core/
│   ├── management/
│   │   └── commands/
│   │       └── seed_demo.py   # Demo users and sample hospital data
│   ├── admin.py
│   ├── consumers.py     # WebSocket consumer (UpdatesConsumer)
│   ├── forms.py         # Model forms & RegisterForm
│   ├── models.py        # Profile, Department, Doctor, Patient, Appointment, Ward, Bed, Admission, MedicalRecord, Medicine, Invoice
│   ├── permissions.py   # Role-based access matrix (ACCESS) & ModuleMixin
│   ├── routing.py       # WebSocket URL patterns (/ws/updates/)
│   ├── signals.py       # Bed sync, Profile auto-creation & live WebSocket pushes
│   ├── tests.py         # Smoke, RBAC, booking, admission & registration tests
│   ├── urls.py          # App routes & DRF router
│   └── views.py         # Dashboard, CRUD views & workflow actions
├── static/              # CSS, JS, images
├── templates/           # HTML templates
├── backup.sh            # JSON database backup script
├── manage.py
└── requirements.txt
Getting Started
1. Clone the repository
bash
git clone https://github.com/manojgn69-lgtm/health-care-mangement-project.git
cd health-care-mangement-project/hms
2. Create a virtual environment & install dependencies

Windows (PowerShell / CMD):

bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

macOS / Linux:

bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
3. Apply migrations & seed demo data
bash
python manage.py migrate
python manage.py seed_demo
4. Run the development server
bash
python manage.py runserver

Open http://127.0.0.1:8000 in your browser.
(Tip: Open two browser windows logged in to see live WebSocket toast notifications when beds, appointments, medicines, or invoices change.)

Demo Accounts

Running python manage.py seed_demo creates the following sample accounts (password for all: hms12345):

Username	Role	Permissions Summary
admin	Admin	Full access to all modules + /admin/
doctor	Doctor	View patients, doctors, beds, pharmacy; manage appointments, admissions & medical records
reception	Receptionist	Manage patients, appointments, admissions & billing; view doctors, beds, records & pharmacy
pharmacy	Pharmacist	Manage pharmacy/medicine inventory; view patients & doctors
REST API Endpoints

All API routes require authentication and are served under /api/:

/api/patients/
/api/doctors/
/api/appointments/
/api/beds/
/api/admissions/
/api/medicines/
/api/invoices/
/stats/ (JSON dashboard summary metrics)
Database Configuration (PostgreSQL / MySQL)

SQLite (db.sqlite3) is used by default. To switch databases, install the driver and set environment variables:

PostgreSQL:

bash
pip install psycopg2-binary
export DB_ENGINE=postgres DB_NAME=hms DB_USER=postgres DB_PASSWORD=secret DB_HOST=localhost DB_PORT=5432
python manage.py migrate

MySQL:

bash
pip install mysqlclient
export DB_ENGINE=mysql DB_NAME=hms DB_USER=root DB_PASSWORD=secret DB_HOST=localhost DB_PORT=3306
python manage.py migrate
Running Tests & Backups

Run the test suite from the hms/ directory:

bash
python manage.py test

Create a JSON data backup (backups/hms_YYYYMMDD_HHMMSS.json):

bash
./backup.sh
Production Checklist
Set environment variables: SECRET_KEY, DEBUG=0, and ALLOWED_HOSTS.
Use PostgreSQL or MySQL instead of SQLite.
Configure channels-redis for CHANNEL_LAYERS in multi-process deployments.
Serve static files via WhiteNoise or Nginx (python manage.py collectstatic).

If your repository has hms/ inside the root folder, save this as README.md at the root (c:\Users\ADMIN\Downloads\hospital_management_system 3\README.md) so GitHub displays it on the repository home page.
