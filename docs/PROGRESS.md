# PROGRESS

_Last updated: 2026-12-10 (Phase 5A package + emergency functional demo)._

## Emergency functional demo (2026-12-10) - written, NOT yet run by the assistant
The assistant's environment had **no Django and no internet**, so none of the code below has been executed or tested by the assistant. Files were compile-checked (`python -m compileall`) and templates were checked for balanced tags only. Run `python manage.py test` (INSTALL_WINDOWS.md step 7) and report the result before relying on any item.

| Priority | Feature | Status |
|---|---|---|
| 1 | Category model (income/expense), default categories per user (signal + `seed_default_categories`), category add/edit/delete (kind locked, delete blocked while used) | Written, tests written, not run |
| 1 | Transactions: add/edit/delete, income/expense, amount/category/date/description, search, type/category/date/status filters, Decimal totals, upcoming handling (counted from their date) | Written, tests written, not run |
| 2 | Real dashboard: monthly income/expenses/net, all-time recorded net, saved-toward-goals (separate), recent transactions, 6-month income vs expense bar chart, category spending bars, empty states, month selector, navy hero kept | Written, tests written, not run |
| 3 | Budgets: overall + category, create/edit(amount)/delete, progress bars, statuses Within / Approaching limit / Limit reached / Over budget, threshold from Profile (default 80%) | Written, tests written, not run |
| 4 | Savings goals: create/edit/archive/delete, contributions add/edit/delete, real progress, excess, separate from expenses | Written, tests written, not run |
| 5 | Reports: monthly summary, expense and income breakdown, budget status, CSV export (month or all, formula-injection safe) | Written, tests written, not run |

Also done: currency lock (D27) now checks real records; `apps/*/migrations/0001_initial.py` for transactions, budgets and goals were **written by hand** (no `makemigrations` was possible). If `makemigrations --check` reports changes, run `makemigrations` once.

Deliberately not done: Phase 5B pages, Settings page, charts library (charts are plain HTML/CSS so they work offline), deployment, edit of a budget's month/category (delete and recreate), "copy last month's budgets".

Temporary sign-in: `LOGIN_URL = /admin/login/` (works because the custom User is email-based and the demo user is staff). Replace in Phase 5B.

## Current phase
**Phase 5A (custom User + Profile): BUILT AND TESTED in the assistant's environment on 2026-12-10. It is NOT usable on the owner's computer until the owner does the controlled local database reset described in `docs/HANDOFF.md` / `README.md` ("Updating an existing local database").**
Phase 5B (registration, login, logout, password change/reset, settings pages) has **not** been started. `DATABASE_DESIGN.md` is approved and unchanged. Nothing has been committed or pushed by the assistant.

## Completed
- [x] Phase 1: brief organised, plan approved, design skill inspected, hosting options researched, nine documents created
- [x] Owner approved decisions D10-D26
- [x] Phase 2: all nine documents inspected, updated and checked for consistency; `DATABASE_DESIGN.md` approved
- [x] D27 approved: currency changes blocked while the user has any transaction, budget, savings goal or goal contribution; categories alone do not lock currency
- [x] Phase 3 V1: created `docs/DESIGN_SYSTEM.md` and `docs/design-system-preview.html` (preserved intact), verified WCAG AA contrast ratios, added T20–T26
- [x] Phase 3 V2: created commercial fintech interactive prototype `docs/design-system-preview-v2.html` with asymmetric hero balance card, live SVG cashflow & grouped-bar charts + table toggles, interactive filters/modal, Budgets, Savings Goals, Reports, Settings (currency lock), Light/Dark themes, and mobile bottom navigation
- [x] Phase 3 V2 browser QA (pass 1): tested `design-system-preview-v2.html` in a live browser across Desktop (`1440x900`, Light & Dark) and Mobile (`375x812`) for all 6 screens; caught 8 layout/CSS/sync issues (including CSS `[hidden]` override, 6-vs-5 Transactions columns, mobile 3-card overflow, missing Net line on SVG chart, static Dec totals, mobile drawer close, sticky sidebar, and minor wrapping) and patched all 8 in `docs/design-system-preview-v2.html`

- [x] Phase 4: Django 5.2 LTS project created (`config/`, `apps/core/`), settings split (base/dev/prod), `TIME_ZONE = "Asia/Karachi"`, SQLite for development, PostgreSQL-ready production settings, `django-tailwind-cli` build working, `--sw-*` tokens implemented, reusable `base.html` (sidebar, top bar, mobile bottom nav, theme toggle, dark navy hero card), `.env.example`, `.gitignore`, `requirements/{base,dev,prod}.txt`, README setup steps. `core` helpers: `TimeStampedModel`, `dates.py`, `money.py`
- [x] Phase 4 verification (assistant's environment, Python 3.12, Linux): `manage.py check` clean; `makemigrations --check` no changes; `migrate` OK; dev server returned HTTP 200 for `/`, the built CSS and `theme.js`; **19 automated tests pass**, including the `Budget.month` first-day CHECK on **SQLite** (valid dates accepted; days 2, 31 and 29 Feb refused by the database; amount 0 refused)

- [x] Phase 5A: `apps/accounts` with email-login `User` (no username), `UserManager`, `Profile` (currency, alert_threshold, theme), `AUTH_USER_MODEL = "accounts.User"`, migration `accounts/0001_initial.py`, admin (User with Profile inline, Profile), 35 new tests
- [x] Phase 5A migration audit: with Django's default user already migrated, adding the custom user fails with `InconsistentMigrationHistory`; reproduced on disposable copies only. Owner audited their local database (all built-in migrations applied, 0 users, `db.sqlite3` present), made and verified a backup `db.sqlite3.backup-20261210-022327` (131,072 bytes, same as the original) and approved a controlled reset. **The owner's real database has not been touched by the assistant**
- [x] Phase 5A verification (assistant's environment, Python 3.12): `manage.py check` clean; `makemigrations --check` no changes; **54 tests pass** (19 Phase 4 + 35 Phase 5A) on Django's separate in-memory test database; rehearsal on an isolated `/tmp` copy: old-state database fails as expected, then backup, delete (of the copy), `migrate` applies everything including `accounts.0001_initial`, `createsuperuser` works and creates a Profile with PKR / light / 80; dev server returned 200 for `/`, `/admin/login/` and the CSS

## In progress
- Waiting for the owner to run the local reset steps (backup already made) and report the results.

## Next
- [ ] Owner: reset the local database and run `migrate` (steps in `README.md`), then `createsuperuser` and the tests, and report the output
- [ ] Owner: make the first Git commit (still pending from Phase 4)
- [ ] Phase 5B: registration, login, logout, password change/reset, settings (see `docs/HANDOFF.md` for the exact task). Starts only after the owner confirms the reset worked

## Open decisions
| Item | Needed by |
|---|---|
| Final hosting and database provider | Phase 10 |

No database-design or design-token decisions remain open.

## Unverified items
- **Owner's local database reset and `migrate`:** rehearsed on an isolated copy only. Not yet run on the owner's computer.
- **Windows:** all Phase 5A testing was on Linux. Windows commands in the README are standard but unverified.
- **Email sending:** password reset (Phase 5B) will use the console email backend locally; real email is a Phase 10 decision.
- **Visual check in a real browser:** no browser was available to the assistant in Phase 4. The home page was verified by HTTP responses and tests, not by eye. Owner should open `http://127.0.0.1:8000/` in Chrome, check Light and Dark, and a narrow window, and confirm the hero card is dark navy in Light mode.
- **Owner's computer:** setup was tested on Linux with Python 3.12, not on Windows/PyCharm. If a step fails on the owner's machine, report the exact message.
- **`Budget.month` CHECK on PostgreSQL:** not yet run (no PostgreSQL available); repeat with the real `Budget` model in Phase 8 and on PostgreSQL in Phase 10.
- **Fonts:** IBM Plex Sans loads from Google Fonts, so it needs an internet connection; the fallback stack is used offline. Self-hosting can be decided later.
- **Production files** (`prod.py`, `requirements/prod.txt`): settings load and `check --deploy` runs, but nothing was deployed or connected to a real PostgreSQL.
- **UI UX Pro Max skill:** still not available; Phase 3 tokens were used as documented.
- Hosting free-tier facts in `ARCHITECTURE.md` section 9 must be re-verified in Phase 10.

## Change log
| Date | Change |
|---|---|
| 2026-12-07 | Phase 1 documents created |
| 2026-12-07 | Phase 2 update: synchronized all 9 docs, resolved D9–D26, updated TESTING budget thresholds |
| 2026-12-08 | D27 approved and synchronized; Phase 2 marked approved |
| 2026-12-08 | Phase 3 V1 completed: `docs/DESIGN_SYSTEM.md`, `docs/design-system-preview.html`, T20–T26, docs synchronized |
| 2026-12-08 | Phase 3 V2 redesign: created `docs/design-system-preview-v2.html` (preserving V1 intact), performed live browser QA across Desktop/Mobile and Light/Dark, fixed 8 discovered layout/sync issues, updated `PROGRESS.md`, `ROADMAP.md`, `HANDOFF.md`, `ARCHITECTURE.md`, `PROJECT_CONTEXT.md`, and `README.md` (`DATABASE_DESIGN.md` preserved unchanged) |
| 2026-12-10 | Phase 4: Django skeleton, settings split, Tailwind build, tokens, base layout, helpers, tests (19 passing), README setup, T28-T37 recorded; `DATABASE_DESIGN.md` unchanged |
| 2026-12-10 | Phase 5A: accounts app (custom email User, manager, Profile), `AUTH_USER_MODEL`, migration 0001, admin, 35 tests (54 total passing), T38-T44 recorded; reset procedure documented; `DATABASE_DESIGN.md` unchanged |
| 2026-12-10 | Emergency demo: transactions, budgets, goals, reports apps, real dashboard, INSTALL_WINDOWS.md, SQLITE_NAME setting; code written but not executed by the assistant (no Django available) |
