# SpendWise Phase 5A + working features: Windows install (PyCharm terminal / PowerShell)

Run every command inside your project folder (the one that contains `manage.py`), with the
virtual environment on: `venv\Scripts\activate` (you should see `(venv)`).

## What is in this ZIP
The complete project, not a patch. It already contains the Phase 5A pieces your local checks said
were missing: `apps\accounts\migrations\0001_initial.py`, `AUTH_USER_MODEL = "accounts.User"` and
`apps.accounts` in `INSTALLED_APPS`. It also adds Categories, Transactions, the real Dashboard,
Budgets, Savings Goals and Reports (no new packages). The ZIP contains no `.env`, `venv` or database
file, so copying it over your project cannot overwrite or delete any of those.

## Install, step by step

**1. Stop the server** (Ctrl+C) and close any PyCharm database window that has `db.sqlite3` open.

**2. Copy the files.** Unzip anywhere. Open the unzipped `spendwise` folder, select everything inside
it and paste into your project folder, choosing **Replace**. (Your `.env`, `venv` and `db.sqlite3`
are not in the ZIP and stay as they are.)

**3. Confirm the Phase 5A files arrived** (these are your own checks, now expected to pass):
```
dir apps\accounts\migrations\0001_initial.py
python manage.py shell -c "from django.conf import settings; print(settings.AUTH_USER_MODEL, 'apps.accounts' in settings.INSTALLED_APPS)"
```
Expected: the file is listed, and the shell prints `accounts.User True`.

**4. Use a NEW database file, leaving your old one untouched.** Django cannot switch to a custom user
on a database that already applied the default user's migrations (it stops with
`InconsistentMigrationHistory`). Your old `db.sqlite3` has no SpendWise data, so instead of resetting
it, point SpendWise at a new file. Open `.env` and add this line at the bottom:
```
SQLITE_NAME=spendwise.sqlite3
```
Your old `db.sqlite3` is not read, changed, moved or deleted. It is still SQLite, in the same folder.

**5. Packages** (nothing new, this just confirms):
```
pip install -r requirements\dev.txt
```

**6. Check the project:**
```
python manage.py check
python manage.py makemigrations --check --dry-run
```
Expected: `System check identified no issues` and `No changes detected`.
If it says changes were detected, run `python manage.py makemigrations` once (it only adds a small
file) and tell me what it printed.

**7. Run the tests** (they use a temporary database and never touch your files):
```
python manage.py test
```
Expected: it ends with `OK`. Send me the last lines if anything fails.

**8. Create the new database:**
```
python manage.py migrate
python manage.py showmigrations accounts transactions budgets goals
```
Every line should show `[X]`.

**9. Create the demo user** (gets the default categories; no fake money data is added):
```
python manage.py create_demo_user
```
It creates `demo@spendwise.test` with password `SpendWiseDemo2026!`. For your own login use
`python manage.py createsuperuser` instead (email, not username).

**9b. (Optional) Fill the demo user with sample data** (PKR transactions, budgets, savings goals and
contributions, dated relative to today; for `demo@spendwise.test` only):
```
python manage.py seed_demo_data
```
It is safe to run again: it skips rows that already exist and never edits or deletes anything.

**10. Build the styles and start:**
```
python manage.py tailwind build
python manage.py runserver
```
Open http://127.0.0.1:8000/ . You are sent to the sign-in form. Sign in with the demo email and
password. (The real register/login pages are Phase 5B; until then SpendWise uses the built-in
sign-in form. "Sign out" is at the bottom of the sidebar on desktop.)

## ZIP structure (top folder is `spendwise`)
```
spendwise/
  manage.py  README.md  INSTALL_WINDOWS.md  .env.example  .gitignore
  config/            settings (base, dev, prod), urls
  requirements/      base.txt, dev.txt, prod.txt (unchanged)
  assets/css/        tokens.css, source.css (unchanged)
  static/js/         theme.js
  templates/         base.html (updated), core/home.html (real dashboard),
                     components/, transactions/, budgets/, goals/, reports/
  apps/
    core/            money, dates, dashboard view, template filters
    accounts/        custom email User + Profile + migrations/0001_initial.py (Phase 5A)
    transactions/    Category, Transaction, migrations/0001_initial.py
    budgets/         Budget, migrations/0001_initial.py
    goals/           SavingsGoal, GoalContribution, migrations/0001_initial.py
    reports/         monthly summary, CSV export
  docs/              project documents (PROGRESS, TESTING, ... updated)
```

## If something goes wrong
- `No installed app with label 'accounts'`: step 2 did not replace `config\settings\base.py`. Copy again.
- `InconsistentMigrationHistory`: step 4 was skipped, so Django is still using the old `db.sqlite3`.
- Page has no styling: run `python manage.py tailwind build` again.
- Anything else: paste the exact error text.
