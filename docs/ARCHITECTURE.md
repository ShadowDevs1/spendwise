# ARCHITECTURE

_Last updated: 2026-12-08 (Phase 3 complete, awaiting approval). Business rules live in `REQUIREMENTS.md`; table details in `DATABASE_DESIGN.md`; visual tokens and wireframes in `DESIGN_SYSTEM.md`._

## 1. Big picture (beginner version)
SpendWise is a classic Django website. The browser asks for a page, Django runs a **view** (a Python function or class), the view reads or writes the **database** through **models**, and Django fills an HTML **template** and sends it back. Tailwind CSS makes it look good; Chart.js draws charts in the browser from data the view provides.

```
Browser -> URL (urls.py) -> View -> Model/QuerySet -> Database
                              |
                              +-> Template (HTML + Tailwind + Chart.js) -> Browser
```

## 2. Django apps (one job each)
| App | Responsibility |
|---|---|
| `accounts` | Custom user, profile, preferences, registration, login, password. **Phase 5A built (files `models.py`, `managers.py`, `admin.py`, migration `0001_initial.py`; `AUTH_USER_MODEL = "accounts.User"`):** `User` (email login), `UserManager`, `Profile`, admin. Registration, login and password pages come in Phase 5B |
| `transactions` | Categories and income/expense transactions, search and filters |
| `budgets` | Budgets, progress calculation, alerts |
| `goals` | Savings goals and contributions (a contribution is owned through its goal) |
| `dashboard` | Dashboard page and chart data endpoints |
| `reports` | Monthly summaries, breakdowns, CSV export |
| `core` | Shared pieces: base templates, `TimeStampedModel`, money helpers, date helpers (today, month start), default categories, ownership mixins, formatting |

## 3. Folder structure
```
spendwise/
├── config/          settings/{base,dev,prod}.py, urls.py, wsgi.py
├── apps/            accounts/ transactions/ budgets/ goals/ dashboard/ reports/ core/
├── templates/       base.html, components/, one folder per app
├── assets/css/      Tailwind source (source.css, tokens.css) - not served directly
├── static/          css/ (built tailwind.css), js/, img/
├── docs/            PROJECT_CONTEXT.md, REQUIREMENTS.md, ARCHITECTURE.md,
│                    DATABASE_DESIGN.md, DESIGN_SYSTEM.md, design-system-preview.html,
│                    design-system-preview-v2.html, ROADMAP.md, PROGRESS.md,
│                    HANDOFF.md, TESTING.md
├── requirements/    base.txt, dev.txt, prod.txt
├── README.md
├── .env.example     names of required environment variables (no secrets)
├── manage.py
└── .gitignore       excludes .env, db.sqlite3, venv
```

## 4. Security architecture
- **Ownership by design:** a custom manager/queryset method `for_user(user)` is the only way views fetch financial rows. An `OwnedObjectMixin` for views calls it and returns **404** for other users' objects. For `GoalContribution` the filter is `goal__user=user`, because a contribution has no `user` column (D25).
- **Forms:** model forms exclude `user`; the view sets it. Category fields are filtered to the user's categories and validated again in `clean()`.
- **Database constraints:** CHECK amount > 0, budget month is day 1, income-only `source`, kind values, alert threshold 1-100; unique budgets (overall and per category), unique lowercase email, unique lowercase category name per user and kind. Foreign keys: `Transaction.category` RESTRICT, `Budget.category` CASCADE (see `DATABASE_DESIGN.md`).
- **Immutable fields:** `user` and `Category.kind` are never changed after creation (forms exclude them, `Category.save()` refuses a kind change, admin shows them read-only).
- **Auth:** Django authentication, password validators, CSRF on all forms, `LoginRequiredMixin` everywhere except register/login.
- **Production settings:** `DEBUG=False`, secure cookies, HTTPS redirect, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, secrets from environment variables.
- **Tests:** cross-user access tests for every model and view (see `TESTING.md`).

### Validation layers (D24, T18)
1. **Database:** simple, always-true rules (positive amounts, uniqueness, first-of-month, allowed values).
2. **Model `clean()`:** rules that look at other rows or today's date (category belongs to user and matches kind, date window, budget category is an expense category).
3. **Forms:** friendly messages and user-filtered choices; they call the model rules.
4. **Services:** every write that is not a form (registration, seeding, imports) calls `full_clean()` before `save()`.

### Registration flow
One `transaction.atomic()` block creates the User, the Profile and (from Phase 7) the user's copy of the default categories. If any step fails nothing is saved (T6).

## 5. Money handling
A small helper module in `core` provides `quantize_money()`, `format_money()` (currency symbols per `DATABASE_DESIGN.md`) and safe percentage functions. All arithmetic uses `Decimal`; rounding is `ROUND_HALF_UP` to 2 places. Amounts are validated to 0.01 to 99,999,999.99. Currency is display-only; because nothing is converted, `Profile.can_change_currency()` blocks a currency change while the user has any transaction, budget, savings goal or goal contribution (D27). Budget status compares exact `Decimal` values; displayed percentages round down. A test fails the build if a model money field is not a `DecimalField`.

**Dates and timezone:** settings use `TIME_ZONE = "Asia/Karachi"` and `USE_TZ = True`. Code never calls `date.today()`; it uses a `core` helper built on `timezone.localdate()` so tests can freeze "today". Month boundaries are Karachi months.

## 6. Frontend approach
Server-rendered Django templates with small reusable partials (stat card, table, empty state, form field, alert) specified in `docs/DESIGN_SYSTEM.md`. Tailwind via the standalone CLI (`django-tailwind-cli`), so Node.js is not needed. JavaScript is limited to charts, filters, theme switching (`light`/`dark`/`system`), and accessible chart-to-table toggles.

## 7. Settings and environments
`base.py` shared (`AUTH_USER_MODEL`, `TIME_ZONE`, `USE_TZ`, `LANGUAGE_CODE`); `dev.py` (SQLite, debug, console email); `prod.py` (PostgreSQL via `DATABASE_URL`, WhiteNoise for static files, security flags). Chosen by the `DJANGO_SETTINGS_MODULE` environment variable. Django is pinned to 5.2 LTS (T28); secrets come from `.env` via python-decouple (T29).

## 8. Design system (finalized in Phase 3 — `docs/DESIGN_SYSTEM.md`)

**Approved direction (D9) & Phase 3 tokens:** Minimalism & Swiss, IBM Plex Sans (tabular numerals for money/dates), professional fintech/SaaS look, blue primary (`#1E40AF` light / `#2563EB` dark), green income (`#047857` light / `#34D399` dark), **muted** crimson overspending (`#9F2B2B` light / `#E28080` dark, 7.36:1 / 5.83:1 contrast), **light theme by default** (`#F5F7FA` / `#F8FAFC` canvas, `#FFFFFF` cards) with dark theme (`#0B1120` / `#0F172A` canvas, `#131C2E` / `#192134` cards), responsive desktop (`248px` sidebar) and mobile (`5-item` bottom navigation). Full tokens, components, states, and wireframes live in `docs/DESIGN_SYSTEM.md` with V1 static preview (`docs/design-system-preview.html`) and the **V2 commercial fintech interactive prototype (`docs/design-system-preview-v2.html`)**.

**Phase 1–2 inspection record (preserved):** The notes below record how the `UI UX Pro Max` skill was inspected in Phase 1 and which of its outputs were adopted (note: the skill folder was not present in the Phase 3 session, so Phase 3 built on these recorded notes and verified all contrast ratios mathematically):
| Area | Skill result (Phase 1) | Applied in SpendWise (`DESIGN_SYSTEM.md`) |
|---|---|---|
| Product match | "Personal Finance Tracker": primary style Glassmorphism + Dark OLED; secondary Minimalism & Swiss, Flat | **Minimalism & Swiss** used; Glassmorphism excluded (blur hurts dense tables). |
| Layout pattern | App Shell: sidebar, filter/search bar, KPI strip, data table, detail panel | Adopted: `240px` desktop sidebar; 5-item bottom nav on `<768px` mobile. |
| Colors | Trust blue `#1E40AF`, secondary `#3B82F6`, green `#059669`, bright red `#DC2626`, dark `#0F172A` / `#192134` / `#94A3B8` | Adopted semantic tokens with `#F8FAFC` light canvas (avoiding pure-white glare), `#047857` accessible light green, and **muted red `#9F2B2B`** (light) / `#E28080` (dark) replacing bright `#DC2626`. Status always pairs color + icon + text label. |
| Typography | All-in-one returned Caveat/Quicksand (rejected); targeted search returned **IBM Plex Sans** "Financial Trust" + Inter | **IBM Plex Sans** (weights 400–700) with Inter/system fallback and mandatory `tabular-nums`. |
| Motion | Subtle hover 150–300 ms, respect reduced motion | `150ms` hover/focus transitions; `@media (prefers-reduced-motion: reduce)` disables transitions and Chart.js animations. |
| Charts | Line (trend), horizontal bar (category), grouped bar (income vs expenses); avoid color-only encoding; data-table fallback | Chart.js with synchronized "View as data table" toggle (`aria-pressed`) on every chart. |
| Checklist | SVG icons only (no emojis), visible focus, ≥4.5:1 contrast, cursor-pointer, 375/768/1024/1440px, reduced motion | Adopted as Phase 3 and Phase 10 acceptance checklist. |

## 9. Hosting and persistence (decision deferred to Phase 10)
Principle: the app host and the database host are separate concerns. The app can sleep or be redeployed; **the database must be persistent and recoverable.**

Checked December 2026 (limits change, re-verify before deciding):

| Option | What it is | Free-tier facts found | Concern for financial data |
|---|---|---|---|
| Render web service | Deploys from GitHub | Free web service spins down when idle (slow first load) | Free filesystem is not persistent: **never use SQLite there** |
| Render Postgres (free) | Database next to the app | 256 MB RAM, 1 GB storage, expires after 30 days, deleted after a 14-day grace period, no backups | **Not suitable** for lasting data |
| Neon (free Postgres) | Managed Postgres | 1 GB storage, 100 compute-hours/month, scales to zero when idle | At the storage cap it stays readable but refuses growing writes; check backup/restore limits |
| Supabase (free Postgres) | Managed Postgres | 500 MB per project, 2 projects, pauses after a week of inactivity, no backups on free | Pausing needs manual resume; keep own dumps |
| Prisma Postgres (free) | Managed Postgres | 2 GB, 200,000 operations/month | Operation limit; check it suits Django |
| PythonAnywhere | Python-focused host | Limited free tier | Verify custom-domain support on free before relying on it |
| Railway / Fly.io | Container hosts | Railway has limited trial credit; Fly.io no real free tier | Not free long-term |

**Leading candidate (not final):** Django app on Render's free web service + free managed PostgreSQL from Neon (or Supabase), connected through `DATABASE_URL`, with static files served by WhiteNoise. Risks to accept: slow first load after idle; database limits; no free backups, so we add a manual `pg_dump` routine and CSV export.

**Custom domain:** `spendwise.shadowdevs.site` needs a CNAME (or similar) record in the Spaceship DNS pointing to the chosen host. **I will not touch your site, repository or DNS.** In Phase 10 I will give you the exact record and you decide whether to add it.

## 10. What is deliberately not included
Currency conversion, savings withdrawals, recurring or auto-copied budgets, category archiving, third-party APIs, background job queues, Docker, React/Vue front end. Each adds complexity that a first version does not need.
