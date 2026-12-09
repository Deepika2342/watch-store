# PostgreSQL & pgAdmin Database Migration Guide

This guide explains how to handle your **PostgreSQL database (`watch_store_db`)** when moving the **TimeCraft Watch Store** project from your current PC to a new PC.

---

## Why Your Database Is Not on GitHub

GitHub only stores your **source code** and **Django migration files** (`accounts/migrations/`, `products/migrations/`, `cart/migrations/`, `orders/migrations/`):

- **Migrations** = the blueprint/structure of your tables.
- **PostgreSQL (pgAdmin)** = the actual saved data (users, watches, categories, brands, orders, carts, banners, coupons, reviews, and admin menu permissions).

Because database data lives locally in PostgreSQL, choose **one** of the two paths below when setting up on a new PC.

---

## Which Option Should You Choose?

| Situation | What to Do |
| :--- | :--- |
| You only have test data and want a **clean start** | Use **Option A** (Fresh Database) |
| You want to **keep all existing users, watches, orders, banners, coupons, and settings** | Use **Option B** (pgAdmin Backup & Restore) |

---

## Option A: Start with a Fresh Database (New PC Only)

1. Open **pgAdmin** on the new PC.
2. Expand **Servers** → **PostgreSQL** → right-click **Databases** → **Create** → **Database...**.
3. Enter Database name: `watch_store_db` → click **Save**.
4. In your project terminal (with `.venv` activated and `.env` configured), run:

```powershell
python manage.py migrate
python manage.py seed_admin_menus
python manage.py seed_watches
python manage.py createsuperuser
```

---

## Option B: Move Your Existing Database Using pgAdmin (Recommended to Keep Data)

### Part 1: Backup (Export) from Your Old PC

1. Open **pgAdmin** on your **old PC**.
2. Expand **Servers** → **PostgreSQL** → **Databases**.
3. Right-click **`watch_store_db`** → click **Backup...**.
4. Under the **General** tab:
   - **Filename:** Click the folder/browse icon and save it as something clear, e.g. `C:\Users\<YourName>\Desktop\watch_store_backup.backup`.
   - **Format:** Select **`Custom`** *(recommended because it works cleanly with pgAdmin's Restore tool)*.
   - **Encoding:** Leave default (`UTF8`).
5. Click **Backup**.
6. Wait for the **"Backup completed successfully"** notification in the bottom-right corner.
7. Copy these items to your new PC (using a USB drive, OneDrive, or Google Drive):
   - `watch_store_backup.backup`
   - Your `.env` file (remember to update `DB_PASSWORD` on the new PC if your PostgreSQL password changes)
   - Your `media/` folder (only if it exists in `watch-store/media/` from uploaded watch/banner/profile images)

---

### Part 2: Restore (Import) on Your New PC

1. Install **PostgreSQL** (which includes **pgAdmin**) on your **new PC**.
2. Open **pgAdmin**, connect to your local PostgreSQL server, and enter the `postgres` password you chose during installation.
3. Right-click **Databases** → **Create** → **Database...**.
4. Set **Database** to `watch_store_db` (or match whatever `DB_NAME` is in your `.env`) → click **Save**.
5. Right-click the newly created empty **`watch_store_db`** → click **Restore...**.
6. Under the **General** tab:
   - **Format:** Select **`Custom or tar`**.
   - **Filename:** Browse and select your copied `watch_store_backup.backup` file.
   - **Role name:** Leave blank or select `postgres`.
7. *(Optional)* If you restored into a database whose owner/username differs from the old PC, open the **Options** tab (or **Data Options** depending on pgAdmin version) and enable **Do not save -> Owner** (`--no-owner`).
8. Click **Restore** and wait for **"Restore completed successfully"**.

---

### Part 3: Verify in Django on the New PC

Inside your cloned `watch-store` folder (with `.venv` activated and `.env` updated with the new PC's `DB_PASSWORD`):

```powershell
python manage.py migrate
python manage.py check
python manage.py runserver
```

- `migrate` should say `No migrations to apply.` (or apply any newer migrations if code changed).
- Do **not** run `createsuperuser` or `seed_watches` again if your restored backup already has your admin user and watches.
- If you added any new admin sidebar menus in code since the backup, you can safely run `python manage.py seed_admin_menus` (it updates/creates menu items without deleting existing data).

---

## Option C: Command-Line Alternative (`pg_dump` / `pg_restore`)

If you prefer using PowerShell / Terminal instead of the pgAdmin GUI:

**On Old PC (Export):**

```powershell
pg_dump -U postgres -h 127.0.0.1 -p 5432 -Fc -f watch_store_backup.backup watch_store_db
```

**On New PC (Create DB & Restore):**

```powershell
psql -U postgres -h 127.0.0.1 -p 5432 -c "CREATE DATABASE watch_store_db;"
pg_restore -U postgres -h 127.0.0.1 -p 5432 --no-owner -d watch_store_db watch_store_backup.backup
```

---

## Common pgAdmin / PostgreSQL Issues & Fixes

1. **`pg_dump` / `pg_restore` binary path error in pgAdmin:**
   - In pgAdmin, go to **File → Preferences → Paths → Binary paths**.
   - Set **PostgreSQL Binary Path** to your PostgreSQL `bin` folder (e.g., `C:\Program Files\PostgreSQL\17\bin` or whichever version you installed), click **Save**, then retry Backup/Restore.
2. **`FATAL: password authentication failed for user "postgres"`:**
   - Your `.env` file has the old PC's `DB_PASSWORD`. Open `.env` on the new PC and update `DB_PASSWORD` to the PostgreSQL password you set on the new PC.
3. **`FATAL: database "watch_store_db" does not exist`:**
   - Create `watch_store_db` in pgAdmin first before running `Restore...` or `python manage.py migrate`.
4. **Tests fail with `permission denied to create database`:**
   - Ensure `DB_USER` in `.env` (`postgres` by default) has `CREATEDB` / superuser privileges so `python manage.py test` can create its temporary test database.
