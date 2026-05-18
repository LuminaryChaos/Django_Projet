# HotelReserve – Hotel & Appointment Reservation System

A complete, production-ready MVP built with **Django**, **MySQL**, **Celery**, **FullCalendar.js**, and **Bootstrap 5**.

---

## ✅ Features

- **User Management** — Registration, login, profile, reservation history
- **Room Catalog** — with photos, amenities, star ratings, add-ons, and location filtering
- **Multi-step Booking** — Select → Confirm → Payment → Confirmation
- **Real-time Availability** — FullCalendar.js shows booked/available dates
- **Reservation Management** — Admin dashboard: approve, reject, modify bookings
- **Celery Reminders** — Confirmation, 24h reminder, and cancellation emails (async)
- **Review System** — Post-stay star ratings with sub-scores
- **Simulated Payment** — Fake card flow (no real gateway)

---

## 📋 Prerequisites

| Tool | Version |
|---|---|
| Python | 3.10+ |
| MySQL | 8.0+ |
| Redis | 6.0+ (for Celery broker) |
| pip | latest |

---

## 🚀 Quick Start

### 1. Clone / navigate to the project

```bash
cd hotel_reservation
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create MySQL database

```sql
CREATE DATABASE hotel_reservation_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. Configure environment variables

Copy `.env.example` to `.env` and fill in your values:

```bash
copy .env.example .env   # Windows
cp .env.example .env     # macOS/Linux
```

Edit `.env`:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DB_NAME=hotel_reservation_db
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=127.0.0.1
DB_PORT=3306
REDIS_URL=redis://127.0.0.1:6379/0
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
```

> **Email in development**: The default `EMAIL_BACKEND` is `console` — emails print to the terminal. No SMTP needed to demo the app.

### 6. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Create a superuser (admin)

```bash
python manage.py createsuperuser
```

### 8. Load demo data (optional but recommended)

```bash
python manage.py seed_demo_data
```

This creates:
- 3 amenities (WiFi, Pool, Gym)
- 5 add-ons (Breakfast, Airport Transfer, Spa, etc.)
- 6 sample rooms with full descriptions

### 9. Collect static files

```bash
python manage.py collectstatic --noinput
```

---

## 🏃 Running the Application

You need **3 terminal windows** for the full experience:

**Terminal 1 – Django dev server:**
```bash
python manage.py runserver
```

**Terminal 2 – Celery worker:**
```bash
celery -A hotel_reservation worker -l info
```

**Terminal 3 – Celery Beat (periodic tasks like reminders):**
```bash
celery -A hotel_reservation beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

Visit: **http://127.0.0.1:8000**

---

## 📁 Project Structure

```
hotel_reservation/
├── hotel_reservation/       # Project config
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── views.py             # Home view
├── accounts/                # User auth & profiles
├── rooms/                   # Room catalog
├── reservations/            # Booking flow + admin
│   └── tasks.py             # Celery email tasks
├── reviews/                 # Review system
├── templates/               # All HTML templates
│   ├── base.html
│   ├── home.html
│   ├── accounts/
│   ├── rooms/
│   ├── reservations/
│   └── reviews/
├── static/
│   ├── css/style.css
│   └── js/
│       ├── calendar.js      # FullCalendar integration
│       ├── booking.js       # Multi-step booking logic
│       └── payment.js       # Simulated payment formatting
├── media/                   # Uploaded files (room photos, avatars)
├── manage.py
├── requirements.txt
└── .env.example
```

---

## 🔧 Admin Dashboard

- **Django Admin**: http://127.0.0.1:8000/admin/ (full CRUD on all models)
- **Custom Admin Panel**: http://127.0.0.1:8000/reservations/manage/dashboard/ (approve/reject/modify reservations — staff only)

---

## 🔑 Key URLs

| URL | Description |
|---|---|
| `/` | Home landing page |
| `/rooms/` | Browse & filter rooms |
| `/rooms/<slug>/` | Room detail with FullCalendar |
| `/reservations/book/<slug>/step1/` | Start booking |
| `/accounts/register/` | Create account |
| `/accounts/login/` | Login |
| `/accounts/history/` | My reservations |
| `/reservations/manage/dashboard/` | Admin panel (staff only) |

---

## ⚙️ Celery Beat – Periodic Tasks

After running `migrate`, configure a periodic task in Django admin:

1. Go to **Django Admin** → **Periodic Tasks** → **Add**
2. Name: `Daily Reminder Check`
3. Task: `reservations.tasks.check_and_send_reminders`
4. Schedule: Every 24 hours (Crontab: `0 8 * * *` for 8 AM daily)

---

## 🧪 Test Booking Flow

1. Register or login
2. Browse rooms at `/rooms/`
3. Click a room → view FullCalendar availability
4. Click **Book Now** → Step 1 (dates + add-ons)
5. Step 2: confirm + special requests
6. Step 3: fill fake card (`4111 1111 1111 1111`, any future date, any CVV)
7. Step 4: see confirmation with booking reference
8. As admin: visit `/reservations/manage/dashboard/` to manage bookings
