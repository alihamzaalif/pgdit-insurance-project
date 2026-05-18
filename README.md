# ShieldSure — Insurance Recommendation & Premium Estimation System

A complete Django web application for a final-year student project. It helps users determine their insurance risk level, estimated premium, and recommended insurance type using rule-based logic.

---

## Quick Setup (5 Steps)

### Step 1 — Install Python & Django
Make sure Python 3.10+ is installed. Then run:
```bash
pip install django
```

### Step 2 — Navigate into the project
```bash
cd insurance_system
```

### Step 3 — Run database migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 4 — Create a superuser (admin access)
```bash
python manage.py createsuperuser
```

### Step 5 — Run the development server
```bash
python manage.py runserver
```

Then open your browser at: **http://127.0.0.1:8000**

---

## Admin Panel
Visit: http://127.0.0.1:8000/admin/
Use the superuser credentials you created in Step 4.

---

## Project Structure

```
insurance_system/
├── insurance_system/        # Django project config
│   ├── settings.py          # All project settings
│   ├── urls.py              # Root URL config
│   └── wsgi.py
├── core/                    # Main application
│   ├── models.py            # Database models
│   ├── views.py             # All view functions
│   ├── forms.py             # Django forms
│   ├── urls.py              # App URL patterns
│   ├── admin.py             # Admin configuration
│   ├── recommendation_engine.py  # Core logic (risk, premium, plan)
│   └── templates/core/      # All HTML templates
│       ├── home.html
│       ├── register.html
│       ├── login.html
│       ├── dashboard.html
│       ├── form.html
│       ├── result.html
│       └── history.html
├── templates/
│   └── base.html            # Base layout with sidebar & navbar
├── db.sqlite3               # SQLite database (auto-created)
├── requirements.txt
└── README.md
```

---

## Features
- User Registration, Login, Logout
- Dashboard with statistics (total assessments, avg premium, top plan)
- Risk Distribution Chart (Chart.js doughnut)
- Insurance Assessment Form (9 fields)
- Rule-based Recommendation Engine (no ML)
- Result Page with explanation & print/PDF export
- History Page with sorting
- Django Admin Panel
- Fully responsive with Tailwind CSS (CDN)
- Professional navy & gold insurance theme
