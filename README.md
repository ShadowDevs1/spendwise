# SpendWise – Smart Student Expense & Budget Management System

A modern personal finance web app for university students: track income and expenses, set budgets, watch savings goals and understand spending habits.

> **Status (2026-12-10):** Phase 4 and Phase 5A (custom email-login user and Profile) are done. The demo build adds working **Categories, Transactions, Dashboard, Budgets, Savings Goals and Reports (with CSV export)**. Phase 5B (register/login pages, settings page) is **not** built yet: pages use the built-in sign-in form until then. **Install on Windows: see `INSTALL_WINDOWS.md`.** Progress: `docs/PROGRESS.md`.

## Tech stack
| Layer | Choice |
|---|---|
| Language / framework | Python, Django (standard project layout, modular apps) |
| Frontend | Django templates, HTML, CSS, JavaScript |
| Styling | Tailwind CSS via `django-tailwind-cli` (standalone CLI, no Node.js required) |
| Charts | Chart.js |
| Database | SQLite (local development), PostgreSQL (production) |
| Version control | Git + GitHub (own repository) |
| IDE | PyCharm |
| Design | Minimalism & Swiss (premium fintech SaaS), IBM Plex Sans, primary `#1E40AF`, income `#047857`, muted red `#9F2B2B` (dark `#E28080`), light theme default (`#F5F7FA`/`#FFFFFF`) plus dark theme (`#0B1120`/`#131C2E`) — see `docs/DESIGN_SYSTEM.md` |
| Locale | Timezone Asia/Karachi; currencies PKR (default), USD, EUR, GBP, AED, SAR; no conversion |

## Working features (demo build)
Categories (income/expense, defaults per user), transactions (add/edit/delete, search, type/category/date/status filters, upcoming handling), real dashboard (monthly income, expenses, net; all-time recorded net; recent transactions; income-vs-expense chart; category spending; empty states), monthly overall and category budgets with progress and statuses (80% warning from your profile threshold), savings goals with contributions kept separate from expenses, monthly report with category breakdown and CSV export. All amounts are `Decimal`; every query is filtered by the signed-in owner.

## Planned features
Accounts and profile, dashboard with charts (monthly and all-time net balance), income and expense transactions, categories, monthly and category budgets with alerts, reports (including CSV export), savings goals with contributions, user preferences (currency, theme), responsive UI.

## Documentation map
| File | Purpose |
|---|---|
| `README.md` | This overview |
| `docs/PROJECT_CONTEXT.md` | What the project is, roles, decision authority, all decisions |
| `docs/REQUIREMENTS.md` | Functional and non-functional requirements and the Business Rules |
| `docs/ARCHITECTURE.md` | How the system is structured |
| `docs/DATABASE_DESIGN.md` | Tables, relationships, constraints, calculation rules (approved) |
| `docs/DESIGN_SYSTEM.md` | Complete UI/UX design tokens, components, states, and page wireframes (Phase 3) |
| `docs/design-system-preview.html` | V1 static browser preview (preserved) |
| `docs/design-system-preview-v2.html` | **V2 commercial fintech interactive prototype (latest Phase 3 preview)** |
| `docs/ROADMAP.md` | The 10 phases, their status and "done" criteria |
| `docs/PROGRESS.md` | What is finished and what is next |
| `docs/HANDOFF.md` | How to resume work in a new session |
| `docs/TESTING.md` | Test strategy and checklists |

## Getting started (Windows + PyCharm, step by step)
You need: Python 3.10 - 3.13 (check with `python --version`), Git, and PyCharm. Commands below are for **PyCharm's Terminal** (bottom of the window) or Windows PowerShell, opened **inside the `spendwise` folder** (the one that contains `manage.py`).

1. **Open the project.** In PyCharm: File > Open > choose the `spendwise` folder.
2. **Create a virtual environment** (a private box for this project's Python packages):
   `python -m venv venv`
3. **Turn it on:**
   `venv\Scripts\activate`
   (PowerShell may refuse. If it says scripts are disabled, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, answer Y, then try again.) You should see `(venv)` at the start of the line. On Mac/Linux use `source venv/bin/activate`.
4. **Install the packages:**
   `pip install -r requirements/dev.txt`
5. **Create your private settings file.** Copy `.env.example` to a new file named `.env` (same folder): `copy .env.example .env`. Then make a secret key by running
   `python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"`
   and paste the result in `.env` after `DJANGO_SECRET_KEY=` (replace `change-me`). **Never share or commit `.env`.**
6. **Create the local database:** `python manage.py migrate` (on a brand-new setup only; if you already have a `db.sqlite3` from Phase 4, read "Updating an existing local database" below first)
7. **Build the styles** (downloads a small helper program once, about 120 MB, internet needed):
   `python manage.py tailwind build`
8. **Run the tests:** `python manage.py test` - it should end with `OK`.
9. **Create your admin login** (email, not username): `python manage.py createsuperuser`, then you can sign in at http://127.0.0.1:8000/admin/ after step 10.
10. **Start the site:** `python manage.py runserver` and open http://127.0.0.1:8000/ in Chrome. Stop it with Ctrl+C.

Tell the assistant the result of each step (or paste any error message exactly).

**While designing pages later**, run `python manage.py tailwind watch` in a second terminal so styles rebuild automatically, or use `python manage.py tailwind runserver` to run both together.

**Set PyCharm's interpreter:** File > Settings > Project > Python Interpreter > Add Interpreter > Existing > choose `venv\Scripts\python.exe`.

### Updating an existing local database (Phase 5A, one time only)
> **Superseded by `INSTALL_WINDOWS.md`**, which starts a new SQLite file (`SQLITE_NAME` in `.env`) so the old `db.sqlite3` is never reset or deleted. The older steps below are kept for reference.

SpendWise now uses its own user model (login by email). Django cannot switch to it on a database that was already migrated with the default user, so your existing `db.sqlite3` must be replaced with a fresh one. It holds no SpendWise data (0 users), and you already made a backup.

**Part 1 - safe, do these now (nothing is deleted or changed in your database):**
1. Stop the site if it is running (Ctrl+C). Close any PyCharm database window that has `db.sqlite3` open.
2. Check your backup is still there. In the terminal: `dir db.sqlite3*` - you should see `db.sqlite3` and `db.sqlite3.backup-20261210-022327`, both 131072 bytes.
3. Commit what you have first, so you can always see what changed: `git status` then `git add .` and `git commit -m "Phase 4 working"` (skip if you already committed).
4. Unzip the new `spendwise-phase5a-accounts-2026-12-10.zip` into a temporary folder. Copy everything inside its `spendwise` folder into your project folder and choose **Replace**. The ZIP contains no `.env`, `venv` or `db.sqlite3`, so those stay untouched. New things you should see: the folder `apps\accounts`, and changes in `config\settings\base.py`, `docs\` and this README.
5. Turn on the virtual environment: `venv\Scripts\activate`. No new packages are needed.
6. Run the tests. They use a separate temporary test database and never touch `db.sqlite3`: `python manage.py test` - expect `Ran 54 tests` and `OK`.
7. Do **not** run `python manage.py migrate` or open the admin yet. Tell the assistant the test result.

**Part 2 - the reset. WAIT for the assistant's go-ahead before doing this part.** When you get it, the sequence will be: confirm the backup still exists, move `db.sqlite3` out of the project folder, then run `python manage.py migrate` (19 migrations, including the new `accounts.0001_initial`), then `python manage.py createsuperuser`, then `python manage.py test` and start the site. The exact commands will be given at that time.

### First Git commit and GitHub (manual, owner only)
1. Create an empty repository on github.com named `spendwise` (no README, no .gitignore).
2. In the terminal: `git init`, `git add .`, `git status` (check that `.env`, `db.sqlite3` and `venv` are **not** listed), `git commit -m "Phase 4: Django project setup"`.
3. Connect and push with the commands GitHub shows under "push an existing repository". The assistant cannot do this for you.

### Project layout
`config/` settings and URLs - `apps/core/` shared helpers - `templates/` HTML - `assets/css/` Tailwind source and design tokens - `static/` built CSS and JavaScript - `requirements/` package lists - `docs/` all project documents.

## Hosting
Target address: https://spendwise.shadowdevs.site (own repository, separate from https://shadowdevs.site). The existing website, its repository and its DNS records must not be changed without explicit approval. See `docs/ARCHITECTURE.md` section 9.
