# PROJECT_CONTEXT

_Last updated: 2026-12-10 (Phase 4 setup built and tested; awaiting owner confirmation of manual steps)._

## Summary
SpendWise is a university Software Engineering course project: a personal finance app for students. Users record income and expenses, set budgets, track savings goals and view reports.

## People and roles
- **Owner (student, beginner):** performs manual setup and configuration; approves each phase.
- **Technical supervisor (ChatGPT, per the owner's setup):** acts as decision-maker; its guidance reaches the assistant through the owner.
- **Implementation assistant (Claude in Phases 1–2; Antigravity temporarily continuing from Phase 3):** acts as senior software architect, Django developer, UI/UX designer, documentation manager and implementation engineer; explains manual tasks step by step in simple language.

## Working rules
1. Phases run in order; each is built, tested and approved before the next begins.
2. No application code until the owner approves the current phase.
3. Beginner-friendly explanations for every decision and manual step.
4. Do not modify the owner's existing website, repository or DNS without explicit approval.
5. Avoid unnecessary external APIs and paid services.
6. Never claim to have edited, tested, committed or pushed something unless it actually happened.
7. Do not restart completed work; keep all project documents consistent with each other.

## Decision authority
The assistant may decide on its own anything that improves security, reliability, usability or maintainability, follows Django and Python best practice, does not conflict with approved requirements, and adds no unnecessary cost or dependency. Choose the safest, most maintainable option, explain it briefly and record it below as a **T-decision**. Do not ask the owner about minor details.

**Always ask first** for: major product changes, changes to approved requirements, paid services, hosting purchases, DNS changes, irreversible actions.

## Owner-approved decisions
| # | Decision | Status |
|---|---|---|
| D1 | One `Transaction` table with a `kind` (income / expense) | Approved |
| D2 | Custom Django user model from the first migration | Approved |
| D3 | Money uses `Decimal` / `DecimalField`, never `float` | Approved |
| D4 | Default currency PKR; no conversion in v1 (see D18; changing currency: see D27) | Approved |
| D5 | SQLite locally; PostgreSQL in production | Approved (provider chosen in Phase 10) |
| D6 | Every financial record has an owner; ownership enforced in queries and views; cross-user tests required | Approved |
| D7 | Budgets unique per user + month + category | Approved |
| D8 | Category ownership validated before assigning to a transaction | Approved |
| D9 | Design: Minimalism & Swiss, IBM Plex Sans, professional fintech/SaaS look, blue primary, green income, muted red overspending, light theme default plus dark theme, responsive desktop and mobile. Exact color values and tokens are finalized in Phase 3 | Approved |
| D10 | Default categories copied to each user at registration | Approved |
| D11 | Savings-goal contributions stay separate from transactions | Approved |
| D12 | Transaction dates may be up to 30 days in the future | Approved |
| D13 | Monthly net balance and all-time recorded net balance shown separately; savings contributions shown separately and not deducted again as expenses | Approved |
| D14 | Overall and category budgets are independent | Approved |
| D15 | Budgets are created manually each month in v1 | Approved |
| D16 | No savings withdrawals in v1; contributions can be edited or deleted; may exceed the target; completion capped at 100% with excess shown separately | Approved |
| D17 | Budget status: below 100% Within budget; exactly 100% Limit reached; above 100% Over budget | Approved |
| D18 | Currencies: PKR, USD, EUR, GBP, AED, SAR; PKR default | Approved |
| D19 | Timezone Asia/Karachi | Approved |
| D20 | `Transaction.category` uses RESTRICT; `Budget.category` uses CASCADE | Approved |
| D21 | Category kind cannot change after creation; category names are case-insensitively unique | Approved |
| D22 | Emails normalized to lowercase | Approved |
| D23 | `Budget.month` is the first day of its month, enforced by a database constraint | Approved |
| D24 | Important validations are enforced in the appropriate application layers | Approved |
| D25 | `GoalContribution.user` is derived from its goal (no stored column) | Approved |
| D26 | Timestamps on Category, Budget, SavingsGoal and GoalContribution | Approved |
| D27 | Changing the preferred currency is blocked while the user has any transaction, budget, savings goal or goal contribution (no conversion, so old amounts would be silently relabeled). If all of these are deleted, changing is allowed again. Categories alone do not lock currency | Approved 2026-12-08 (refines D4) |

## Technical decisions made by the assistant (Phase 2)
_Reviewed by the technical supervisor on 2026-12-08: **T1, T4 and T10 explicitly approved**; the Phase 2 design as a whole is approved, so all T-decisions stand._

| # | Decision | Why |
|---|---|---|
| T1 | Only transactions dated today or earlier count in totals, balances and budget progress; later ones show as "Upcoming" | One simple rule; planned money is not yet real money |
| T2 | Amounts: 0.01 to 99,999,999.99, at most 2 decimals | Realistic for students; fits `Decimal(12,2)` with large headroom |
| T3 | Earliest allowed date 2000-01-01 | Catches typos such as year 0202 |
| T4 | Category names unique ignoring case **per user and per kind** | Default list has "Other" for both income and expense |
| T5 | Custom user drops `username`; email is the only login | Matches D2 and the email-login requirement |
| T6 | Profile and default categories are created in the same database transaction as the user; Category seeding is wired in Phase 7, with a backfill command | Category model arrives in Phase 7; no half-created users |
| T7 | `source` allowed only on income (database CHECK) | Keeps data clean |
| T8 | Contribution dates cannot be in the future | A contribution is money already set aside |
| T9 | Budget month: 2000-01 up to 12 months ahead | Allows planning without absurd dates |
| T10 | Budget status uses exact `Decimal` comparison; displayed percent rounds down | 100% never appears before the limit is reached |
| T11 | Currency format: PKR "Rs", USD "$", EUR "€", GBP "£", AED and SAR by code | Readable and unambiguous |
| T12 | Unused categories can be deleted (their budgets go too, with a warning); used ones cannot | Follows D20 |
| T13 | Goal deadline must be today or later when set or changed | Avoids meaningless deadlines |
| T14 | Owner fields are never changed after creation | Protects ownership rules |
| T15 | Payment method defaults to cash | Fewer clicks |
| T16 | Profile theme default is `light` | Follows D9 |
| T17 | Contributions cannot be added to an archived goal | Archive means finished |
| T18 | All writes go through ModelForms or services that call `full_clean()` | Same rules in forms, admin and shell |
| T19 | Shared abstract `TimeStampedModel` for timestamps | One place, no repetition |

## Technical decisions made by the assistant (Phase 3)
_Made during Phase 3 UI/UX Design System creation (2026-12-08); documented in `docs/DESIGN_SYSTEM.md`._

| # | Decision | Why |
|---|---|---|
| T20 | Verified WCAG AA color tokens: light canvas `#F8FAFC`, card `#FFFFFF`, primary `#1E40AF`, income `#047857`, **muted red `#9F2B2B`** (7.36:1 on white), warning `#B45309`, control border `#64748B` (≥3:1); dark canvas `#0F172A`, card `#192134`, primary `#2563EB`/`#60A5FA`, income `#34D399`, muted red `#E28080`, warning `#FBBF24` | Avoids pure-white glare, tones down bright `#DC2626` into a calm muted crimson, and passes ≥4.5:1 text contrast mathematically |
| T21 | Typography uses `IBM Plex Sans` (400/500/600/700) with `Inter, system-ui, sans-serif` fallback and `tabular-nums lining-nums` on all money, percentages, and dates | Aligns ledger columns vertically so figures are easy to scan |
| T22 | Theme switching (`light` / `dark` / `system`) uses Tailwind's `.dark` class on `<html>` applied by a tiny `<head>` script before first paint | Prevents flash of wrong theme (FOUC) without extra dependencies |
| T23 | Standardized 18-icon inline SVG set (zero emojis) and mandatory icon + text label on every status badge | Meets NFR accessibility and "never color alone" rules without external icon CDNs |
| T24 | Every Chart.js chart includes a "View as data table" toggle (`aria-pressed`) and disables animations when `prefers-reduced-motion: reduce` is set | Makes charts accessible to screen readers, keyboard users, and motion-sensitive users |
| T25 | Responsive shell: `240px` left sidebar on desktop (`≥1024px`), slide-over drawer on tablet (`768px`), and 5-item bottom nav (`Dashboard`, `Transactions`, `Budgets`, `Goals`, `More`) with `≥44px` targets on mobile (`375px`) | Fits all key student flows cleanly on small screens with zero horizontal scroll |
| T26 | Tokens expressed as `--sw-*` CSS custom properties and previewed in standalone `docs/design-system-preview.html` (V1) and `docs/design-system-preview-v2.html` (V2 commercial fintech prototype) | Integrates cleanly with `django-tailwind-cli` in Phase 4 without Node.js or build dependencies |
| T27 | V2 visual redesign upgrades the Dashboard to an asymmetric hero-balance layout (`#0F172A`→`#172554` focal monthly net card + distinct all-time & savings companion cards), interactive cashflow/category charts with table toggles, data-derived insights, and zero developer jargon in UI copy | Delivers a commercial fintech SaaS product aesthetic rather than an admin/style-guide demo |

## Technical decisions made by the assistant (Phase 4)
_Made on 2026-12-10 while building the Django skeleton. None change an approved requirement or `DATABASE_DESIGN.md`._

| # | Decision | Why |
|---|---|---|
| T28 | Django pinned to **5.2 LTS** (`Django==5.2.20`, security support until April 2028); not the newest 6.x | Long-term support suits a project that runs for months; supports `CheckConstraint(condition=...)` and Python 3.10-3.13 |
| T29 | Settings use `python-decouple` to read `.env`; `DJANGO_SECRET_KEY` has **no default** (the app refuses to start without it). `dev.py` defaults `ALLOWED_HOSTS` to localhost only | Secrets never live in code (SR-7); a forgotten key fails loudly |
| T30 | `django-tailwind-cli==4.10.1` with Tailwind CLI **4.1.18** pinned (`TAILWIND_CLI_VERSION`); the CLI binary downloads once into `.django_tailwind_cli/` (git-ignored) | Same CSS on every machine; no Node.js |
| T31 | Tailwind source files live in `assets/css/` (`source.css`, `tokens.css`), **not** `static/css/`; the built file is `static/css/tailwind.css` (git-ignored, built with `python manage.py tailwind build`) | Keeps source CSS out of `collectstatic` (the package warns otherwise). Supersedes the `static/css/tokens.css` path mentioned in `DESIGN_SYSTEM.md` section 2 |
| T32 | Hero balance card uses its own tokens `--sw-hero-*` that are **not overridden** in `.dark`, so it is dark navy (`#0F172A` to `#172554`) in both themes; a test guards this | Owner requirement for V2 |
| T33 | Until Phase 5, the theme choice is stored in the browser (`localStorage` key `sw-theme`, default light); Phase 5 will sync it with `Profile.theme`. Before-paint script in `base.html` prevents a theme flash (T22) | No Profile model exists yet |
| T34 | Phase 4 `HomeView` is a placeholder with **no financial numbers** ("Rs —"); navigation entries for pages not built yet are shown disabled, never as dead links | Honors "never show fabricated values" |
| T35 | `Budget.month` CHECK is proven with a throw-away probe model in `apps/core/tests/test_budget_month_check.py` (same constraint text as `DATABASE_DESIGN.md`); the real `Budget` model still arrives in Phase 8 and the check is repeated there and on PostgreSQL | Closes the Phase 4 "CHECK proven on SQLite" criterion without building Phase 8 early |
| T36 | Production settings (`prod.py`) use `dj-database-url`, WhiteNoise, HTTPS redirect, secure cookies, HSTS 1 hour with **no** subdomain flag and no preload | The main site `shadowdevs.site` shares the parent domain, so HSTS must not cover subdomains by accident; raise gradually in Phase 10. `check --deploy` shows only the two warnings about these two flags, intentionally |
| T37 | Animations: Phase 4 provides only the 150 ms hover/press transitions, the 250 ms progress-bar token and the reduced-motion rule. Chart.js, progress-bar and count-up animation are built in Phase 6 with real data | As instructed in the handoff |

## Technical decisions made by the assistant (Phase 5A)
_Made on 2026-12-10. None change an approved requirement or `DATABASE_DESIGN.md`._

| # | Decision | Why |
|---|---|---|
| T38 | `accounts.Profile` has exactly the approved fields: `user` (1:1, CASCADE), `currency` (default PKR), `alert_threshold` (default 80, CHECK 1-100) and `theme` (default light). **It has no `created_at`/`updated_at`**, because D26 lists the models with timestamps and Profile is not one | The Phase 5A request named only currency and theme and "timestamps where appropriate"; the approved design wins. `alert_threshold` is included now so it does not need a second migration |
| T39 | User and Profile are created in one `transaction.atomic()` inside `User.save()` (no signals), and the manager also wraps creation in a transaction. Every path is covered: manager, `createsuperuser`, admin, plain `User(...).save()` | Realises T6; a failed Profile rolls the user back (tested) |
| T40 | Emails are trimmed and fully lowercased (Django's built-in helper only lowercases after `@`). Done in `UserManager`, `User.save()` and the admin forms. The database also enforces `UniqueConstraint(Lower("email"))` | D22; `bulk_create` skips `save()`, so the DB constraint is the last safety net (tested) |
| T41 | Introducing `AUTH_USER_MODEL` after Django's built-in `admin` migrations were applied makes `migrate` fail with `InconsistentMigrationHistory`. The only safe fix on a development database is a controlled reset (backup, delete, `migrate`), approved by the owner on 2026-12-10 after a verified backup. Migration history is never edited by hand | Reproduced twice on disposable copies; no real data existed (0 users) |
| T42 | `Profile.can_change_currency()` and `Profile.clean()` implement D27 now; `_has_financial_records()` returns `False` until Phases 7-8 extend it to Transaction, Budget, SavingsGoal and GoalContribution. The locked case is covered by a test that simulates it | Rule exists from day one; nothing is faked |
| T43 | Admin: custom `UserAdmin` (email, no username) with a Profile inline, `ProfileAdmin`, and admin forms that lowercase email before the uniqueness check. Uses Django 5.2's `AdminUserCreationForm` | Without this the default admin would look for `username` and break |
| T44 | Currency labels are display text only (for example "PKR - Pakistani Rupee"); choices are built from `settings.SUPPORTED_CURRENCIES` so the list lives in one place | D18 / BR-13 |

## Glossary
- **Transaction:** one income or expense entry.
- **Upcoming:** a transaction dated after today (up to 30 days ahead); not counted yet.
- **Net balance:** income minus expenses (savings contributions are separate).
- **Budget:** a spending limit for a month, overall or for one category.
- **Savings goal / contribution:** a target amount, and the amounts set aside toward it.
- **Ownership check:** code that makes sure a user can only touch their own records.
