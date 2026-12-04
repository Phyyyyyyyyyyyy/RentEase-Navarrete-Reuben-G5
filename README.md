# RentEase: Rental Management Platform

RentEase connects **property owners**, **tenants**, **staff**, and **administrators** in one web app. Owners list properties, tenants find and apply for rentals and pay rent, and admins manage who can access what.

## 🌐 Live Deployment

| | |
|---|---|
| **Deployment Link** | **https://rentease-g5.onrender.com** |
| **GitHub Repository** | https://github.com/Phyyyyyyyyyyyy/RentEase-Navarrete-Reuben-G5 |
| **Final SRS** | [`docs/RentEase-Navarrete-Reuben-G5-SRS.pdf`](docs/RentEase-Navarrete-Reuben-G5-SRS.pdf) |

> The site runs on Render's free plan, which **sleeps after 15 minutes without visitors**. The first page load after that can take up to a minute while it wakes up. After that it's fast.

### Test Accounts

One test account per role. These are **test passwords only**, used for grading and the demo.

| Role | Username | Email | Password |
|---|---|---|---|
| Admin | `admin` | admin@rentease.local | `RentEase@2026` |
| Property Owner | `owner` | owner@rentease.local | `RentEase@2026` |
| Tenant | `tenant` | tenant@rentease.local | `RentEase@2026` |
| Staff | `staff` | staff@rentease.local | `RentEase@2026` |

You can sign in with either the username or the email. Sample data is already loaded, so the core feature can be tried right away:

- **Tenant:** browse 3 sample properties, apply for a vacant unit, see one pending and one approved application in **My Applications**, and see monthly rent with a confirmed cash payment and a GCash payment awaiting confirmation in **Rent & Payments**.
- **Property Owner:** manage the 3 properties and 7 units, approve or reject the tenant's pending application, and confirm or reject the tenant's GCash payment (reference `1002003004005`) in **Rent Payments**.
- **Admin:** manage users, roles, properties, applications, and payments in **Users & Access** (the Django admin, `/django-admin/`).

| Layer | Technology |
|---|---|
| Backend and frontend | **Django 6**, full stack: views and Django templates |
| Database | **PostgreSQL** hosted on **Supabase** |
| File uploads | Private **Supabase Storage** bucket (S3 API), shown through signed links |
| Hosting | **Render** web service: **gunicorn** app server, **WhiteNoise** for static files, HTTPS |
| Styling | **Tailwind CSS v4** plus the original RentEase stylesheet |
| Authentication | Django's built-in auth (hashed passwords, sessions) |

> **Current phase: Final increment – Deployment and Final SRS.**
> Built and deployed: the Account Feature, the core feature (property listing and rental applications), rent payments, and the PD3 hardening.
> Lease management, maintenance requests, and the staff and admin record pages are future work. They appear as "Soon" in the sidebar.
> The PD2 and PD3 reports and the Final SRS are in [`docs/`](docs/).

---

## Core Feature: Property Listing & Rental Applications

RentEase exists to match vacant rental units with tenants. The core feature covers that whole flow, end to end:

1. A **Property Owner** lists a property and adds its units (rent, size, Vacant/Occupied).
2. A **Tenant** browses properties with vacant units, opens one, and applies for a unit.
3. The tenant tracks the application in **My Applications** and can **edit** or **withdraw** it while it's pending.
4. The owner **approves** or **rejects** it. Approving marks the unit Occupied and rejects the other pending applications for that unit.

| Requirement | How it's done |
|---|---|
| **Vertical slice** | `Property`, `Unit`, and `Application` models (PostgreSQL on Supabase), Django views/forms/URLs in `properties/`, and templates in `templates/properties/`. |
| **CRUD** | Owners: create, view, edit, delete properties and units. Tenants: create, view, edit, and withdraw applications. Owners update application status (approve/reject). |
| **Validation** | Required fields, rent above zero, no duplicate properties (same owner, name, address, and city), unique unit names per property, no past move-in dates, only vacant units, one pending application per tenant per unit, only pending applications can be edited, withdrawn, or decided. Success and error messages on every action. |
| **Linked to the user** | `Property.owner` and `Application.tenant` are ForeignKeys to `User`. Every query is filtered by the logged-in user, so other users' records return 404. |
| **Role-based access** | `@role_required` limits owner pages to Property Owners and tenant pages to Tenants. Each dashboard links to its role's pages. Admins manage all records in the Django admin. |
| **Relationships** | `User 1─* Property 1─* Unit 1─* Application *─1 User` |

---

## Account Feature

| Requirement | How it's done |
|---|---|
| **Registration** | `/register/` collects first and last name, username, email, contact number, account type, and a password with confirmation. Every field is required. Email format is validated. Username and email must be unique (case-insensitive). Passwords must match and pass Django's password validators. Success and error messages are shown. |
| **Hashed passwords** | Built on Django's `UserCreationForm` and `set_password()`, so passwords are stored as PBKDF2 hashes (`pbkdf2_sha256$...`) and never as plain text. |
| **Login / logout** | `/login/` accepts a username or an email. Invalid credentials show an error message. A **Sign out** button in the top bar and the sidebar ends the session (POST request with CSRF protection). |
| **Protected pages** | Dashboards and the profile pages use `@login_required` (directly or through `@role_required`). A logged-out visitor is sent to the login page. |
| **Role-based dashboards** | Four roles: **Admin**, **Property Owner**, **Tenant**, **Staff**. After login, each user goes to their own dashboard, with content and sidebar navigation for that role. Typing another role's dashboard URL sends the user back to their own dashboard with an error message. |
| **User profile** | Users view their own details at `/profile/` and update their name, email, contact number, and profile photo at `/profile/edit/`. The URL never contains a user ID, and the views always use the logged-in user, so nobody can view or edit another person's profile. |

## Browse Properties & My Applications (Tenant)

| Feature | Details |
|---|---|
| **Browse** | Lists only properties that have at least one vacant unit, with a "starts at" rent and a vacant-unit count. Tenants can search by name, address, or city, and filter by property type and maximum monthly rent. |
| **Property details** | Shows the description, amenities, owner contact, and every unit (bedrooms, bathrooms, floor area, rent, Vacant/Occupied). |
| **Apply** | The tenant picks a vacant unit, an optional move-in date, and a message for the owner. Occupied units, units from another property, past move-in dates, and a second pending application for the same unit are all rejected. A database constraint also enforces one pending application per tenant per unit. |
| **My Applications** | Shows only the logged-in tenant's applications, with status tabs (Pending, Approved, Rejected, Withdrawn). Pending applications can be edited (move-in date and message) or withdrawn. A tenant can't see, edit, or withdraw anyone else's. |

## My Properties & Applications (Property Owner)

| Feature | Details |
|---|---|
| **My Properties** | Lists only the owner's own properties, with unit, vacant, and pending-application counts. Owners can add, edit, and delete properties. An owner can't list the same property twice (same name, address, and city, ignoring case). |
| **Units** | On each property's page, owners add, edit, and delete units (name, bedrooms, bathrooms, floor area, rent, Vacant/Occupied). Unit names must be unique within a property, and rent must be above zero. |
| **Applications** | Lists applications for the owner's units, with status tabs (Pending first). Pending applications can be approved or rejected. Approving marks the unit Occupied and rejects the other pending applications for that unit. A unit that's already occupied can't be approved. |
| **Ownership** | Every owner query is filtered by the logged-in owner, so another owner's properties, units, and applications return 404. |

Admins can also manage properties, units, and applications in the Django admin.

## Rent Payments (GCash and In Person)

| Feature | Details |
|---|---|
| **Monthly rent** | Once an application is approved, the tenant is billed the unit's rent every month while the unit is occupied. Billing starts in the month of the move-in date (never before approval), and each month's rent is **due on the last day of the month**. Unpaid months show as Overdue after the due date. Bills are created automatically when a payments page or dashboard opens, so no scheduled job is needed. |
| **Owner GCash details** | Owners add their GCash number (`09XXXXXXXXX`), account name, and optionally their GCash QR code on **Edit profile**. |
| **Pay with GCash (tenant)** | The tenant sees the owner's GCash number, name, and QR code, sends the money in the GCash app, then submits the amount, date, the 13-digit reference number, and optionally a receipt screenshot. A reference number can't be submitted twice. The payment counts only after the owner confirms it. Tenants can cancel a submission while it's pending. |
| **Confirm GCash (owner)** | **Rent Payments** lists GCash payments waiting for confirmation (with a sidebar badge). The owner checks each one against their GCash history, then confirms it or rejects it with a reason. |
| **In person or upfront (owner)** | On a tenant's payment page the owner records money received in cash, by bank transfer, or another way. It counts immediately. The amount starts at the full balance ("mark as paid"), and the owner can change it to whatever the tenant actually paid. Each month also has a **Mark paid** shortcut. A mistaken entry can be voided. |
| **Balance** | Confirmed payments are applied to the oldest unpaid month first, so partial payments work. Anything paid beyond the balance (paying upfront) is shown as advance credit and covers the following months. |
| **Ownership** | Tenants see only their own rent and payments; owners only their own tenants'. Anyone else gets a 404. |

> RentEase doesn't move money itself. GCash has no public API for sending to a personal GCash number, so tenants pay the owner directly in the GCash app and the owner confirms the reference number.

Public registration offers only **Tenant** and **Property Owner**. **Admin** and **Staff** accounts are created by an admin from **Users & Access** (the Django admin).

### Pages

| URL | Who can open it | Purpose |
|---|---|---|
| `/register/` | Anyone | Create a Tenant or Property Owner account |
| `/login/` | Anyone | Sign in with username or email |
| `/dashboard/` | Logged in | Redirects to the dashboard for your role |
| `/dashboard/admin/` | Admin | User statistics, recent registrations, admin shortcuts |
| `/dashboard/owner/` | Property Owner | Property, unit, and pending-application stats; recent applications |
| `/dashboard/tenant/` | Tenant | Tenant workspace |
| `/dashboard/staff/` | Staff | Tenant and owner counts, staff workspace |
| `/profile/` | Logged in | View your own profile |
| `/profile/edit/` | Logged in | Edit your own profile and photo |
| `/browse/` | Tenant | Search properties with vacant units; filter by type and maximum rent |
| `/browse/<id>/` | Tenant | Property details and units; apply for a vacant unit |
| `/applications/` | Tenant | Your applications, filterable by status; withdraw pending ones |
| `/applications/<id>/edit/` | Tenant | Edit the move-in date and message of a pending application |
| `/owner/properties/` | Property Owner | Your properties; add, edit, delete |
| `/owner/properties/<id>/` | Property Owner | Manage a property's units |
| `/owner/applications/` | Property Owner | Approve or reject applications for your units |
| `/payments/` | Tenant | Monthly rent, balance, and payment history |
| `/payments/<id>/gcash/` | Tenant | Pay rent to the owner's GCash and submit the reference number |
| `/owner/payments/` | Property Owner | Confirm GCash payments; every tenant's balance |
| `/owner/payments/tenancy/<id>/` | Property Owner | A tenant's months and history; record in-person or upfront payments |
| `/django-admin/` | Admin | Manage users, roles, and active status |

---

## Getting Started (Windows / PowerShell)

### Prerequisites
- [Python 3](https://www.python.org/downloads/)
- A free [Supabase](https://supabase.com) account
- [Node.js](https://nodejs.org/), needed only if you change styles (see [Styling](#styling-tailwind-css))

### 1. Clone and install

```powershell
git clone https://github.com/Phyyyyyyyyyyyy/RentEase-Navarrete-Reuben-G5.git
cd RentEase-Navarrete-Reuben-G5
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
```

### 2. Get your Supabase connection string

1. Create a project at [supabase.com](https://supabase.com) and write down the **database password**.
2. Click the green **Connect** button at the top of the project dashboard.
3. Choose **Direct** (Connection string), scroll to **Session pooler**, and copy the URI. It looks like this:
   ```
   postgresql://postgres.<project-ref>:[YOUR-PASSWORD]@aws-1-<region>.pooler.supabase.com:5432/postgres
   ```

### 3. Create `.env`

Copy `.env.example` to `.env` and fill it in:

```env
SECRET_KEY=<any long random string>
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=postgresql://postgres.<project-ref>:<password>@aws-1-<region>.pooler.supabase.com:5432/postgres
```

- Replace `[YOUR-PASSWORD]` **including the square brackets** with your real password.
- If the password contains special characters, URL-encode them: `#` → `%23`, `@` → `%40`, `/` → `%2F`, `:` → `%3A`. Alternatively, reset it in Supabase to letters and numbers only.
- To generate a secret key, run:
  `.\venv\Scripts\python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`

> 🔒 `.env` holds your database password. It's listed in `.gitignore`. **Never commit it.**

### 4. Create the tables, seed accounts, and run

```powershell
.\venv\Scripts\python manage.py migrate
.\venv\Scripts\python manage.py seed_demo_users       # optional: one demo account per role
.\venv\Scripts\python manage.py seed_demo_properties  # optional: 3 properties, 7 units, applications, rent payments
.\venv\Scripts\python manage.py runserver
```

Open **http://127.0.0.1:8000/**. Press `Ctrl+C` in the terminal to stop the server.

Next time, you only need the `runserver` command. The tables and accounts are already stored in Supabase.

> **Tip:** you can activate the virtual environment with `.\venv\Scripts\Activate.ps1` and then type just `python manage.py ...`. The prompt shows `(venv)` when it's active.

---

## Deployment Steps (Render + Supabase)

These are the steps followed to put RentEase online at https://rentease-g5.onrender.com. The deployed site uses the same Supabase project as the database and file storage.

### What's in the repository for deployment

| File | Purpose |
|---|---|
| `render.yaml` | Render **Blueprint**: one free Python web service in Singapore, deployed from `main`, with its environment variables listed (secrets are entered in Render, never committed) |
| `build.sh` | Build command: installs packages, runs `collectstatic`, applies all migrations, and seeds the test accounts and sample data (skips anything that already exists) |
| `requirements.txt` | Includes `gunicorn` (production server) and `whitenoise` (static files) |
| `.python-version` | Tells Render to use Python 3.14 |
| `config/settings.py` | Production settings, all read from environment variables (see below) |

### Production settings

| Setting | How it's set |
|---|---|
| `DEBUG` | `False` (environment variable). Users only ever see the custom error pages. |
| `SECRET_KEY` | Generated by Render (`generateValue`) and stored as an environment variable. Not in the code. |
| Database | `DATABASE_URL` environment variable: the Supabase **Session pooler** connection string. Not in the code. |
| `ALLOWED_HOSTS` / `CSRF_TRUSTED_ORIGINS` | Render sets `RENDER_EXTERNAL_HOSTNAME` (`rentease-g5.onrender.com`), and `settings.py` adds it to `ALLOWED_HOSTS` and `https://rentease-g5.onrender.com` to `CSRF_TRUSTED_ORIGINS`. Extra domains can be added with the `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` variables (comma-separated). |
| HTTPS | On Render, `http://` redirects to `https://`, the session and CSRF cookies are HTTPS-only, and HSTS is on. `python manage.py check --deploy` passes. |
| Static files | `collectstatic` runs during the build; WhiteNoise serves the compressed files through gunicorn. |
| Uploads | The five `SUPABASE_S3_*` environment variables point uploads at the private Supabase Storage bucket. |
| Server | `gunicorn config.wsgi:application --workers 2 --timeout 120` (not `runserver`). |
| Logs | Server errors are printed with their tracebacks to Render's **Logs** tab. |

### Steps

1. **Supabase database.** In the Supabase project, click **Connect** and copy the **Session pooler** URI (port 5432). This is `DATABASE_URL`.
2. **Supabase Storage.** In **Storage**, create a private bucket (Public bucket **off**). In **Storage → S3**, copy the **endpoint** and **region**, then click **New access key** and copy the **Access key ID** and **Secret access key** (the secret is shown only once).
3. **Merge to `main`.** The deployment files were built on `deploy/production-settings`, merged into `develop` by Pull Request, then `develop` into `main` by Pull Request. Render deploys from `main`.
4. **Create the service from the Blueprint.** In the [Render dashboard](https://dashboard.render.com), click **New → Blueprint**, connect the GitHub repository, and pick `main`. Render reads `render.yaml` and creates the **rentease-g5** web service.
5. **Enter the secrets.** Render asks for the variables marked `sync: false`. Paste each value:

   | Variable | Value |
   |---|---|
   | `DATABASE_URL` | Supabase Session pooler URI from step 1 |
   | `SUPABASE_S3_ENDPOINT` | `https://<project-ref>.storage.supabase.co/storage/v1/s3` |
   | `SUPABASE_S3_REGION` | The project's region, e.g. `ap-south-1` |
   | `SUPABASE_S3_ACCESS_KEY_ID` | Access key ID from step 2 |
   | `SUPABASE_S3_SECRET_ACCESS_KEY` | Secret access key from step 2 |
   | `SUPABASE_S3_BUCKET` | The bucket name |

   `SECRET_KEY` is generated by Render and `DEBUG` is already `False`.
6. **Deploy.** Render runs `build.sh` (install, `collectstatic`, `migrate`, seed) and then starts gunicorn. The build log ends with the migrations applied and the seeded accounts.
7. **Check the live site** in a private window: the home page redirects to HTTPS, CSS and images load, each test account can sign in, the core feature works (browse → apply → approve), a profile photo can be uploaded, and a made-up URL such as https://rentease-g5.onrender.com/nope/ shows the custom 404 page.

Every push to `main` deploys again automatically. Migrations and seeding run on each deploy; seeding never duplicates data.

---

## Local Demo Accounts

`seed_demo_users` creates these accounts, all with the password **`RentEase@2026`**. They're the same accounts as on the live site:

| Role | Username | Email |
|---|---|---|
| Admin | `admin` | admin@rentease.local |
| Property Owner | `owner` | owner@rentease.local |
| Tenant | `tenant` | tenant@rentease.local |
| Staff | `staff` | staff@rentease.local |

You can also run `python manage.py createsuperuser`. Superusers automatically get the Admin role.

---

## Checking That It Uses Supabase

**In Supabase:** open **Table Editor** → `accounts_user`. The accounts appear there, and the `password` column contains only `pbkdf2_sha256$...` hashes. Register a new user in the app, refresh the table, and the new row appears.

**From the terminal:**
```powershell
.\venv\Scripts\python manage.py shell -c "from django.db import connection; print(connection.vendor, connection.settings_dict['HOST'])"
```
This should print `postgresql aws-1-<region>.pooler.supabase.com`.

---

## Database Security (Supabase)

Supabase exposes tables in the `public` schema through its Data API, which uses the `anon` and `authenticated` roles. RentEase doesn't use that API; Django connects directly as `postgres`. After every `migrate`, `accounts/db_security.py` automatically:

- enables **Row Level Security** on every table in `public`, and
- revokes all `anon` and `authenticated` privileges on those tables.

As a result, nobody can read data such as `accounts_user` through the Data API, and Supabase's "RLS Disabled in Public" and "Sensitive Columns Exposed" warnings are resolved. Django isn't affected, because the `postgres` role bypasses RLS.

---

## Uploaded Files (Supabase Storage)

Profile photos, GCash QR codes, and payment receipts are stored in a **private Supabase Storage bucket**, so they show on every computer. Pages display them through signed links that expire after one hour. Before this, uploads were saved only in the local `media/` folder, which isn't in Git (PD2 issue ISS-01).

Setup, once per Supabase project:

1. In Supabase, open **Storage** and create a bucket named `media`. Leave **Public bucket** off. Optionally limit files to 5 MB and the type `image/*`.
2. Open **Storage → S3**. Copy the endpoint and region, and click **New access key**.
3. Add the five `SUPABASE_S3_*` lines to `.env`. They're listed in `.env.example`.
4. If you already had uploads in `media/`, copy them to the bucket:
   ```powershell
   .\venv\Scripts\python manage.py upload_local_media
   ```

Without the `SUPABASE_S3_*` lines, uploads are saved to the local `media/` folder as before. Setting only some of them stops the app with an error naming the missing ones. The settings are in `config/storage_config.py`. Tests never upload to the bucket; they keep files in memory.

---

## Error Pages and `DEBUG`

`DEBUG` is read from `.env` and defaults to `False` when it's missing. With `DEBUG=False`, users never see Django's debug or traceback pages. They get RentEase's own pages instead: `templates/404.html`, `500.html`, `403.html`, `403_csrf.html` (expired form), and `400.html`.

To try them locally, set `DEBUG=False` in `.env` and run the server as usual. CSS and images still load because [WhiteNoise](https://whitenoise.readthedocs.io/) serves the static files. Then open a page that doesn't exist, such as http://127.0.0.1:8000/nope/.

---

## Styling (Tailwind CSS)

The site uses one stylesheet, `static/css/main.css`. It's **generated** from `static_src/` by the Tailwind CLI and committed, so the app runs without Node. To change styles:

```powershell
npm install          # one time
npm run tw:watch     # leave running in a second terminal next to runserver
```

- Use Tailwind classes directly in templates, for example `class="rounded-xl bg-brand px-4 py-2 text-white"`.
- Custom brand colors are `brand`, `brand-dark`, `navy`, and `line`. They're defined in `static_src/tailwind.css`.
- The original RentEase styles are in `static_src/legacy/`. They're in a lower CSS layer, so Tailwind classes win when both apply to the same element.
- Example component: `templates/accounts/dashboards/_account_panel.html` is built entirely with Tailwind.
- Before committing, run `npm run tw:build` to produce the minified `main.css`. Don't edit `main.css` by hand.

### Light and dark mode

- The theme button in the top bar (and on the sign-in and register pages) switches between **match device**, **light**, and **dark**. The default, match device, follows the operating system setting and updates live when it changes. The choice is saved in the browser.
- A small script at the top of `templates/base.html` sets `<html data-theme="light|dark">` before the page renders, so the wrong theme never flashes.
- Templates don't need `dark:` classes. In dark mode `static_src/tailwind.css` swaps the palette: the slate scale is inverted and the pale tints (50–300) become deep tints. Legacy components get dark overrides in `static_src/legacy/dark.css`.
- If you use a new colored text class such as `text-violet-700`, add a lighter dark-mode color for it in the `@layer utilities` block of `tailwind.css`. If you use a new pale tint such as `bg-violet-50`, add its variable to the dark palette there.

---

## Tests

Run every test:

```powershell
.\venv\Scripts\python manage.py test
```

Or one part at a time, which is faster:

```powershell
.\venv\Scripts\python manage.py test properties                    # core feature
.\venv\Scripts\python manage.py test properties.test_core_feature  # just the PD3 core feature tests
.\venv\Scripts\python manage.py test accounts payments config      # accounts, payments, error pages, storage
```

A passing run ends with `Ran N tests in ...s` and `OK`. A failing test is listed as `FAIL:` or `ERROR:` with the reason. The full run takes several minutes, because every test talks to the Supabase database over the internet.

| Test file | What it covers |
|---|---|
| `properties/test_core_feature.py` | Core feature (PD3): login required on every page and action, wrong roles, POST-only actions, other users' records (404), invalid input, duplicate submissions, HTML escaping, and the full list → apply → approve flow |
| `properties/tests.py` | Browsing and filters, applying (occupied units, duplicates, past dates), editing and withdrawing applications, owner property/unit management, duplicate properties and units, approving and rejecting |
| `properties/test_data_integrity.py` | Database constraints (rent above zero), protected payment history, blocked deletes of occupied units, upload size limit, invalid URL values |
| `accounts/tests.py` | Registration validation, password hashing, login with username or email, logout, role dashboards, profile ownership |
| `payments/tests.py` | Rent charges, payment allocation, GCash references, owner confirm/reject/void, payment ownership |
| `payments/test_access_control.py` | Payment receipts: only that tenant and owner can open one; the receipts folder can't be reached by file URL |
| `config/test_error_pages.py` | Custom 404, 500, and 403 (CSRF) pages; no debug pages |
| `config/test_storage.py` | Supabase Storage settings and signed links (ISS-01); tests never upload to the real bucket |

Tests use a temporary database and in-memory file storage, so they never change your real data or uploads.

> **Note:** Django creates a temporary `test_postgres` database on Supabase and drops it afterwards. Supabase's connection pooler keeps a connection to it open, which used to make the next run fail with *"database test_postgres is being accessed by other users"*. The project's test runner (`config/test_runner.py`) drops it with `DROP DATABASE ... WITH (FORCE)`, so `python manage.py test` works on every run. `--keepdb` is no longer needed.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'dj_database_url'` (or `django`) | You're using the global Python instead of the venv. Run commands as `.\venv\Scripts\python manage.py ...`, or activate the venv first. |
| `running scripts is disabled on this system` when activating | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or skip activation and use `.\venv\Scripts\python`. |
| `Missing environment variable DATABASE_URL` | `.env` is missing or empty. See [step 3](#3-create-env). |
| `This string is not a valid url` | The password in `DATABASE_URL` still has `[ ]` around it or contains unencoded special characters such as `#`. See [step 3](#3-create-env). |
| Connection timeout | Use the **Session pooler** string, not "Direct connection" (which needs IPv6). |
| Styles look outdated | Hard-refresh with `Ctrl+F5`. If you edited templates with new Tailwind classes, run `npm run tw:build`. |

---

## Project Structure

```
├── config/                 # Django settings (reads .env / environment variables) and root URLs
├── docs/                   # PD2 and PD3 reports and the Final SRS (PDF)
├── properties/             # Core feature: properties, units, rental applications
│   ├── models.py           # Property, Unit, Application
│   ├── forms.py            # Property, unit, and application forms with validation
│   ├── views.py            # Tenant views: browse, apply, my applications (edit, withdraw)
│   ├── owner_views.py      # Owner views: properties, units, approve/reject
│   ├── management/commands/seed_demo_properties.py
│   └── tests.py
├── payments/               # Rent payments
│   ├── models.py           # RentCharge (monthly bill), Payment (GCash, cash, bank, other)
│   ├── billing.py          # Monthly bill creation and balance calculation
│   ├── forms.py            # GCash submission and owner record-payment forms
│   ├── views.py            # Tenant and owner payment pages
│   └── tests.py
├── accounts/               # Account feature app
│   ├── models.py           # Custom User: role, phone, profile_photo, owner GCash details
│   ├── forms.py            # Registration, login, and profile forms
│   ├── views.py            # Auth, role dashboards, and profile views
│   ├── decorators.py       # @role_required
│   ├── backends.py         # Log in with username or email
│   ├── templatetags/       # Icon and sidebar-menu template tags
│   ├── management/commands/seed_demo_users.py
│   └── tests.py
├── templates/              # Base layout, auth pages, dashboards, profile, and properties/ pages
├── static_src/             # Tailwind source (tailwind.css) and original styles (legacy/)
├── static/css/main.css     # Generated stylesheet (npm run tw:build)
├── package.json            # Tailwind CLI scripts (build tooling only)
├── .env.example            # Template for your local .env
├── build.sh                # Render build: install, collectstatic, migrate, seed
├── render.yaml             # Render Blueprint (web service and environment variables)
├── .python-version         # Python version for Render
└── requirements.txt        # Python dependencies (includes gunicorn and whitenoise)
```

---

## Git Workflow

| Branch | Purpose |
|---|---|
| `main` | Stable code only. Updated only by Pull Requests from `develop`. |
| `develop` | Integration branch, created from `main`. |
| `feature/<name>` | One branch per feature, created from `develop` and merged back through a Pull Request (e.g. `feature/readme-tests-docs`, `feature/pd2-report-update`). Merged feature branches are kept. |
| `hardening/<area>`, `test/<area>` | PD3 hardening and tests (e.g. `hardening/access-control`, `test/core-feature-tests`) |
| `fix/<issue>` | Bug fixes (e.g. `fix/iss-01-supabase-storage`, `fix/iss-02-test-database`) |
| `deploy/<task>` | Deployment work (e.g. `deploy/production-settings`, `deploy/readme-and-srs`) |

Flow: work branch (`feature/`, `fix/`, `deploy/`, ...) → Pull Request into `develop` → when the increment is done, Pull Request from `develop` into `main`. When opening a Pull Request on GitHub, set **base** to `develop` (GitHub defaults to `main`).

| Pull Request | From → Into | Contents |
|---|---|---|
| [#1](https://github.com/Phyyyyyyyyyyyy/RentEase-Navarrete-Reuben-G5/pull/1) | `feature/edit-application` → `main` | Tenant edit for pending applications (opened against `main` by mistake) |
| [#2](https://github.com/Phyyyyyyyyyyyy/RentEase-Navarrete-Reuben-G5/pull/2) | `feature/pd2-docs` → `main` | README core feature docs and PD2 report (opened against `main` by mistake) |
| [#3](https://github.com/Phyyyyyyyyyyyy/RentEase-Navarrete-Reuben-G5/pull/3) | `feature/readme-tests-docs` → `develop` | README test and project-structure updates |
| [#4](https://github.com/Phyyyyyyyyyyyy/RentEase-Navarrete-Reuben-G5/pull/4) | `feature/pd2-report-update` → `develop` | Corrected PD2 report and these workflow notes |
| [#5](https://github.com/Phyyyyyyyyyyyy/RentEase-Navarrete-Reuben-G5/pull/5) | `develop` → `main` | Project Development 2 release |

Final increment (deployment):

| Pull Request | From → Into | Contents |
|---|---|---|
| [#21](https://github.com/Phyyyyyyyyyyyy/RentEase-Navarrete-Reuben-G5/pull/21) | `deploy/production-settings` → `develop` | Production settings, `render.yaml`, `build.sh`, gunicorn, sample data for the live demo |
| [#22](https://github.com/Phyyyyyyyyyyyy/RentEase-Navarrete-Reuben-G5/pull/22) | `develop` → `main` | Production deployment release (Render deploys from `main`) |
| `deploy/readme-and-srs` | `deploy/readme-and-srs` → `develop`, then `develop` → `main` | Deployment link, test accounts, and deployment steps in this README; Final SRS PDF in `docs/` |

---

## Roadmap

- [x] **Project Development 1:** Account Feature (registration, login and logout, role dashboards, profile)
- [x] **Project Development 2:** Core Feature — property listing and rental applications
  - [x] Tenant: browse properties and apply, My Applications (edit, withdraw)
  - [x] Owner: property and unit management, application review
- [x] Rent payments: monthly billing, GCash payments to the owner, in-person and upfront payments
- [x] **Project Development 3:** Hardening — validation, access control, data integrity, custom error pages, Supabase Storage for uploads, automated tests
- [x] **Final increment:** Deployment on Render with Supabase, and the Final SRS
- [ ] Lease management (future work)
- [ ] Maintenance requests (future work)
- [ ] Staff and admin pages for property records and applications (future work)
