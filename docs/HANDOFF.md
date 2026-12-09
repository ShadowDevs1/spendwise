# HANDOFF

Use this file to resume work in a new chat or with a new assistant. _Last updated: 2026-12-10._

## Read first (in order)
1. `docs/PROJECT_CONTEXT.md` (rules, roles, decision authority, all decisions D1–D27, T1–T26)
2. `docs/PROGRESS.md` (where we are, open items, unverified items)
3. `docs/REQUIREMENTS.md` (the Business Rules table is the single source of truth)
4. `docs/DATABASE_DESIGN.md` (approved Phase 2 schema)
5. `docs/DESIGN_SYSTEM.md` (Phase 3 tokens, components, states, wireframes)
6. `docs/ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/TESTING.md` as needed

## Current state
- **Phase 2 (database design): APPROVED, unchanged.**
- **Phase 3 (UI/UX, V2): approved as the visual foundation.** V1 preview preserved.
- **Phase 4 (Django setup): built and tested** (see `PROGRESS.md`); owner reported it running at http://127.0.0.1:8000/.
- **Phase 5A (custom User + Profile): BUILT AND TESTED on 2026-12-10** in the assistant's environment: `apps/accounts` (email-login `User`, `UserManager`, `Profile`), `AUTH_USER_MODEL = "accounts.User"`, migration `apps/accounts/migrations/0001_initial.py`, admin, 54 tests passing (19 + 35).
- **The owner's real `db.sqlite3` has NOT been changed.** It still has Django's built-in tables from the old default user. Running `migrate` on it with the new code fails with `InconsistentMigrationHistory` (reproduced twice on disposable copies). The owner audited it (0 users, all built-in migrations applied), made a verified backup `db.sqlite3.backup-20261210-022327` (131,072 bytes) and approved a controlled reset, **but the reset has not been done yet** and must wait for the assistant's go-ahead after the owner has installed the Phase 5A files.
- **Phase 5B (auth pages) has not been started.**
- Decisions T28-T37 (Phase 4) and T38-T44 (Phase 5A) are in `docs/PROJECT_CONTEXT.md`.

### Migrations the owner must run AFTER the local reset
Only one command: `python manage.py migrate`. On an empty database it applies, in this order of dependency: `contenttypes` 0001-0002, `auth` 0001-0012, **`accounts` 0001_initial (new)**, `admin` 0001-0003, `sessions` 0001 (19 migrations in total). `apps/core` has no migrations. Never edit the migration history by hand and never use `--fake`.

Final rule worth remembering (D27): the currency cannot be changed while the user has any transaction, budget, savings goal or goal contribution; it can be changed again after all are deleted; categories alone do not lock it.

## Roles and authority
- Owner: beginner, approves each phase, does manual setup.
- Technical supervisor: ChatGPT (owner's setup). Implementation assistant: architect, Django developer, UI/UX designer, documentation manager.
- The assistant decides minor technical matters itself (security, reliability, best practice, no new cost), records them as T-decisions in `docs/PROJECT_CONTEXT.md` and does **not** keep asking the owner.
- Ask first for: product changes, changes to approved requirements, paid services, hosting purchases, DNS changes, irreversible actions.

## Non-negotiable rules
- Beginner owner: explain manual steps in simple numbered steps.
- No coding before approval of the current phase; complete and test each phase before the next.
- Never claim to have edited, tested, committed or pushed something unless it actually happened. Mark untested things as unverified in `docs/PROGRESS.md`.
- Do not modify https://shadowdevs.site, its repository, or its DNS without explicit approval.
- Money is always `Decimal`. Every financial row has an owner (a contribution's owner is `goal.user`); every query filters by the user; other users' objects return 404.
- Default currency PKR; six supported currencies; no conversion in v1; currency locked while financial records exist (D27). Timezone Asia/Karachi.
- Transaction.category is RESTRICT, Budget.category is CASCADE; category kind never changes; emails are lowercase; Budget.month is always day 1.
- Design tokens follow `docs/DESIGN_SYSTEM.md` (Minimalism & Swiss, IBM Plex Sans, `#1E40AF` primary, `#047857` income, muted red `#9F2B2B` light / `#E28080` dark, `#F8FAFC` light default + `#0F172A` dark theme, SVG icons only, table fallback for all charts). Note: the `UI UX Pro Max` folder referenced in Phase 1/2 (`ui-ux-pro-max-skill-main/.claude/skills/ui-ux-pro-max/`) was not in the Phase 3 upload.

## Environment
PyCharm, Python, Django, Tailwind (`django-tailwind-cli`), SQLite locally, PostgreSQL in production, Chart.js, GitHub (own repo). Target address https://spendwise.shadowdevs.site.

## Continuation prompt for next session (Phase 5B)
> We are continuing SpendWise (`docs/HANDOFF.md`). Phase 5A (custom email User + Profile) is built. I will paste the results of the local database reset (`migrate`, `createsuperuser`, `test`). Read `docs/HANDOFF.md`, `docs/PROGRESS.md`, `docs/PROJECT_CONTEXT.md`, `docs/REQUIREMENTS.md`, `docs/DATABASE_DESIGN.md` (approved, do not change) and `docs/DESIGN_SYSTEM.md`, inspect `apps/accounts` and the existing project without overwriting anything, and never touch my `db.sqlite3` or its backups. Then do **Phase 5B only**: (1) register page (email, password twice, optional first/last name; uses the existing atomic User+Profile creation; lowercases email; blocks case-variant duplicates), (2) login by email, (3) logout as a POST, (4) password change, (5) password reset using the console email backend, (6) settings page for currency (disabled with an explanation when `Profile.can_change_currency()` is False, D27), theme and alert threshold, (7) base layout reads `Profile.theme` for logged-in users and keeps the `localStorage` fallback for visitors, (8) `LOGIN_URL`/redirect settings and `login_required` on app pages, (9) tests, (10) docs, handoff and a verified dated ZIP. Use the V2 design (dark navy hero card in light mode). No Category, Transaction, Budget or Goal models. Explain manual steps in small numbered Windows steps.

## How to end a work session
1. Update `docs/PROGRESS.md` (done / next / open decisions / unverified items / change log).
2. Add new owner decisions (D-x) or assistant decisions (T-x) to `docs/PROJECT_CONTEXT.md`.
3. If a rule changed, update `docs/REQUIREMENTS.md` (Business Rules) first, then every document that mentions it.
4. Say plainly what was and was not saved to the repository (the assistant has no GitHub access unless it actually pushes; never claim otherwise).
