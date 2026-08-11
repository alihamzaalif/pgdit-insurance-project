# ShieldSure — Insurance Recommendation & Premium Estimation System

A complete Django web application for a final-year student project. It helps users determine their insurance risk level, estimated premium, and recommended insurance type using rule-based logic.

---

## Quick Setup (5 Steps)

### Step 1 — Install Python & Django
Make sure Python 3.10+ is installed. Then run:
```bash
pip install django
```

### Step 2 — Navigate into the project folder (where `manage.py` is)

### Step 3 — Run database migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 4 — Create a superuser (admin access)
```bash
python manage.py createsuperuser
```

### Step 5 — Seed insurers and products (first time)
```bash
python manage.py seed_insurance
```

### Step 6 — Run the development server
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
│       ├── form.html
│       └── result.html
├── templates/
│   └── base.html            # Base layout with navbar
├── db.sqlite3               # SQLite database (auto-created)
├── requirements.txt
└── README.md
```

---

## Features
- **No public login** — anyone can get insurance quotes instantly
- **Multiple insurance companies** with different products
- **Admin-editable premiums** per product (base rates, surcharges, multipliers)
- Assessment types: **Personal**, **Car**, and **Business** insurance
- **Multi-quote comparison** — all active insurers quoted on one result page
- Rule-based Recommendation Engine (no ML)
- Django Admin Panel (`/admin/`) for companies, products, and pricing
- Fully responsive with Tailwind CSS (CDN)

## Public URLs
| URL | Purpose |
|-----|---------|
| `/` | Home page |
| `/recommend/` | Insurance assessment form |
| `/result/<id>/` | Quote comparison results |
| `/admin/` | Admin login (staff only) |

## Seed sample insurers (optional)
After migrating, load placeholder companies and products:
```bash
python manage.py seed_insurance
```
Then edit all premium numbers at **http://127.0.0.1:8000/admin/** under *Insurance products* → *Product pricing*.
