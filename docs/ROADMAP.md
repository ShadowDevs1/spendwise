# ROADMAP

_Last updated: 2026-12-10._ Rule: **finish, test, and get approval for each phase before starting the next.**

| # | Phase | Status | Main deliverables | "Done" means |
|---|---|---|---|---|
| 1 | Requirements and planning | Complete | The 9 documents | Owner approved the plan |
| 2 | Database and architecture design | **Complete (approved 2026-12-08)** | Final database design, decisions D10-D27 applied, validation rules, nine documents synchronized, consistency audit | `DATABASE_DESIGN.md` approved, D27 approved |
| 3 | UI/UX design system | **Complete (V2 approved as the visual foundation)** | `docs/DESIGN_SYSTEM.md`, V1 preview `docs/design-system-preview.html` (preserved), **V2 interactive fintech prototype `docs/design-system-preview-v2.html`** (all 6 screens, Light/Dark, responsive, interactive charts) | Owner approves V2 look in browser; accessibility checklist passes |
| 4 | Django project setup | **Built and tested 2026-12-10; awaiting owner confirmation on their computer and first commit** | Project skeleton, settings split (`TIME_ZONE` Asia/Karachi), pin Django version, Tailwind build (`django-tailwind-cli`), Git repo, `.env.example`, base layout + CSS tokens, `core` helpers (`TimeStampedModel`, dates, money) | Home page loads locally; first commit pushed; `Budget.month` CHECK proven on SQLite |
| 5A | Authentication foundation | **Built and tested 2026-12-10; waiting for the owner's local database reset** | Custom user (email login, lowercase), Profile created with user (currency, alert threshold, theme), admin, D27 rule | Model and migration tests pass (54 total) |
| 5B | Authentication pages | Not started (starts after the owner confirms the reset) | Register/login/logout, password change/reset, profile and preferences pages (six currencies with the D27 currency-lock check, theme sync with `localStorage`) | Auth tests pass |
| 6 | Dashboard | Not started | Layout, stat cards (monthly net, all-time net, savings separately), charts with real data, empty states | Numbers match the database; mobile layout OK |
| 7 | Income and expenses | Not started | Category model, default-category seeding at registration plus `seed_default_categories` backfill command, category management, transaction CRUD with date rules and "Upcoming", search/filter, pagination | CRUD, date and cross-user tests pass |
| 8 | Budget management and savings goals | Not started | Budgets (manual monthly, overall and category), progress, status labels, 80% warning, duplicate prevention; goals and contributions (edit, delete, cap, excess) | Budget and goal tests pass |
| 9 | Reports and analytics | Not started | Monthly summary, category breakdown, income vs expenses, trends, CSV export | Report totals reconcile with transactions |
| 10 | Testing and deployment | Not started | Full test pass, security checklist, hosting decision, production PostgreSQL, deployment, backup routine | Live site works; checklist complete |

## Manual tasks you will do (explained step by step when each phase starts)
- Phase 3 review: open `docs/design-system-preview-v2.html` in Google Chrome, test Light/Dark mode, all 6 screens, and narrow/wide windows, and confirm you approve the look.
- Phase 4: install Python and PyCharm settings, create the virtual environment, create the GitHub repository, run the first commands.
- Phase 10: create hosting and database accounts, set environment variables, approve any DNS change.

## Risks
| Risk | Mitigation |
|---|---|
| Beginner overload | Small steps, one phase at a time, simple explanations |
| Free hosting limits | Separate persistent database, manual backups, CSV export |
| Data leakage between users | Ownership design plus mandatory cross-user tests |
| Scope creep | Must/should/could priorities and the out-of-scope list in `REQUIREMENTS.md` |
| A database CHECK behaves differently on SQLite and PostgreSQL | Test it in Phase 4; fallback is written in `DATABASE_DESIGN.md` |
| Category model arrives after registration (Phase 5 vs 7) | Seeding is wired in Phase 7 with an idempotent backfill command |
