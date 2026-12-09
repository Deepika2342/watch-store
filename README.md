# TimeCraft — Watch Store (Django E-Commerce)

A full-stack luxury watch e-commerce web application built with **Django 5.2**, **PostgreSQL**, **django-allauth** (email OTP verification, passwordless login codes, and Google OAuth), and **Tailwind CSS**, featuring a customer storefront, shopping cart, checkout/orders, coupons, and a role-based dynamic admin panel.

---

## Project Structure

```text
watch-store/
├── config/          # Django settings, root URLs, WSGI/ASGI
├── accounts/        # Custom user model, auth/allauth templates, dynamic admin panel, roles & permissions
├── products/        # Watch catalog, categories, brands, banners, reviews, seed command
├── cart/            # Shopping cart & context processor
├── orders/          # Orders, order items, coupons & checkout flow
├── manage.py          # Django CLI entrypoint
├── requirements.txt   # Python dependencies
├── package.json       # Node / Tailwind CLI dependencies
├── .env.example       # Environment variable template (copy to .env)
└── DATABASE_README.md # Detailed pgAdmin / PostgreSQL backup & restore guide
```

---

## Setting Up on a New PC (Complete Migration Guide)

Because `.env`, `.venv/`, `node_modules/`, and your local PostgreSQL database are **not** stored in GitHub, follow these steps whenever you clone this repository on a new computer.

### 1. Install Prerequisites

Make sure these are installed on the new PC before starting:

1. **Git** — [https://git-scm.com/downloads](https://git-scm.com/downloads)
2. **Python 3.12+** (tested on Python 3.14) — [https://www.python.org/downloads/](https://www.python.org/downloads/)
   *(On Windows, check **"Add python.exe to PATH"** during installation.)*
3. **PostgreSQL** — [https://www.postgresql.org/download/](https://www.postgresql.org/download/)
   *(Remember the `postgres` user password you set during installation.)*
4. **Node.js (LTS) & npm** — [https://nodejs.org/](https://nodejs.org/)

---

### 2. Clone the Repository

```powershell
git clone https://github.com/Deepika2342/watch-store.git
cd watch-store
```

---

### 3. Create & Activate a Fresh Python Virtual Environment

> **Important:** Always create a fresh `.venv` on the new PC. Do **not** copy `.venv` from the old PC.

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

*(If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use `.\.venv\Scripts\activate.bat` in Command Prompt.)*

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

### 4. Install Python & Node Dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
npm install
```

---

### 5. Create the PostgreSQL Database

Open **pgAdmin** or **psql** and create the database referenced by `DB_NAME`:

```sql
CREATE DATABASE watch_store_db;
```

*(Using `psql` on Windows/Linux/macOS:)*

```powershell
psql -U postgres -c "CREATE DATABASE watch_store_db;"
```

> **Moving existing data from your old PC?** If you want to restore your old pgAdmin database instead of starting fresh, follow **[`DATABASE_README.md`](DATABASE_README.md)** right after creating `watch_store_db` here, and then skip seeding (`seed_watches`) and `createsuperuser` below.

---

### 6. Configure Environment Variables (`.env`)

Copy `.env.example` to `.env` and fill in your real values:

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

Open `.env` and set:

| Variable | Description |
| :--- | :--- |
| `DJANGO_SECRET_KEY` | A long random string for Django cryptographic signing |
| `DJANGO_DEBUG` | `True` for local development, `False` in production |
| `DB_NAME` | PostgreSQL database name (default: `watch_store_db`) |
| `DB_USER` | PostgreSQL username (default: `postgres`) |
| `DB_PASSWORD` | Your PostgreSQL password on the new PC |
| `DB_HOST` | `127.0.0.1` |
| `DB_PORT` | `5432` |
| `GOOGLE_CLIENT_ID` | Google OAuth Client ID (if using Google Sign-In) |
| `GOOGLE_CLIENT_SECRET` | Google OAuth Client Secret (if using Google Sign-In) |
| `EMAIL_BACKEND` | `django.core.mail.backends.smtp.EmailBackend` (or `django.core.mail.backends.console.EmailBackend` to print OTPs in terminal during local testing) |
| `EMAIL_HOST` | `smtp.gmail.com` |
| `EMAIL_PORT` | `587` |
| `EMAIL_USE_TLS` | `True` |
| `EMAIL_HOST_USER` | Your Gmail address |
| `EMAIL_HOST_PASSWORD` | Your 16-character Gmail App Password (not your normal Gmail password) |
| `DEFAULT_FROM_EMAIL` | Sender email address (usually same as `EMAIL_HOST_USER`) |

> **Tip:** To generate a quick `DJANGO_SECRET_KEY`, run:
> `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`

---

### 7. Run Migrations & Seed Initial Data

Run these commands in order inside your activated `.venv`:

```powershell
python manage.py migrate
python manage.py seed_admin_menus
python manage.py seed_watches
```

- `migrate` creates all database tables.
- `seed_admin_menus` populates the dynamic Admin Panel sidebar items and role permissions.
- `seed_watches` populates sample watch categories, brands, and watches.

---

### 8. Create an Admin User

Create a superuser account (prompts for `Email`, `First name`, `Last name`, and `Password`, and automatically assigns the `ADMIN` role):

```powershell
python manage.py createsuperuser
```

If you ever need to promote an existing customer account to `ADMIN` (or demote back to `USER`):

```powershell
python manage.py set_user_role your-email@example.com ADMIN
```

---

### 9. Run the Development Server

```powershell
python manage.py runserver
```

Then open in your browser:

- **Storefront:** [http://127.0.0.1:8000/store/](http://127.0.0.1:8000/store/)
- **Watch Catalog:** [http://127.0.0.1:8000/watches/](http://127.0.0.1:8000/watches/)
- **Customer Dashboard:** [http://127.0.0.1:8000/dashboard/](http://127.0.0.1:8000/dashboard/)
- **Custom Admin Panel:** [http://127.0.0.1:8000/admin-panel/](http://127.0.0.1:8000/admin-panel/)
- **Django Admin:** [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
- **Sign Up / Login:** [http://127.0.0.1:8000/accounts/login/](http://127.0.0.1:8000/accounts/login/)

---

## Verification & Running Tests

Run Django's system check and automated test suite anytime:

```powershell
python manage.py check
python manage.py test
```

> **Note:** Running `manage.py test` creates a temporary `test_watch_store_db` database in PostgreSQL, so your `DB_USER` must have permission to create databases (the default `postgres` superuser has this).

---

## Optional: Moving Old Data from Your Previous PC

Code and migrations are transferred via GitHub, while **database rows** and **uploaded media files** stay on the old PC:

- **PostgreSQL / pgAdmin backup & restore:** See the step-by-step GUI and CLI instructions in **[`DATABASE_README.md`](DATABASE_README.md)**.
- **Uploaded images:** If you have a `media/` folder with uploaded product, banner, or profile images on the old PC, copy the `media/` folder manually via USB/cloud to the new `watch-store/` folder.
- **Google OAuth on a new PC:** Make sure your Google Cloud OAuth app includes `http://127.0.0.1:8000/accounts/google/login/callback/` (and `http://localhost:8000/accounts/google/login/callback/`) as authorized redirect URIs.
