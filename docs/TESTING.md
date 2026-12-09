# TESTING

_Last updated: 2026-12-10. 54 automated tests exist and pass (`python manage.py test`): 19 in `apps/core/tests/` (Phase 4) and 35 in `apps/accounts/tests/` (Phase 5A). Tests for later phases are still a plan._

## Approach
Django's built-in test framework (`python manage.py test`). Each phase ends with tests passing before approval. Tests are written alongside the feature, not afterwards. Tests that depend on "today" freeze the date through the `core` date helper (timezone Asia/Karachi).

## Test types
| Type | What it checks |
|---|---|
| Model tests | Constraints, validation, immutable fields, delete behavior, string output |
| Form tests | Backend validation of amounts, dates, category ownership and kind |
| View tests | Login required, correct templates, filters, pagination |
| Security tests | Cross-user access (below) |
| Calculation tests | Decimal totals, rounding, balances, budget and goal numbers |
| Manual UI checks | Responsive layouts, keyboard navigation, charts |

## Mandatory security tests (every protected model: Category, Transaction, Budget, SavingsGoal, GoalContribution)
1. Anonymous user is redirected to login.
2. User A cannot view, edit or delete user B's object (expect 404, no change in database).
3. User A's lists never contain user B's rows.
4. User A cannot assign user B's category to a transaction or budget (form error).
5. A category of the wrong kind cannot be assigned (income category on an expense; income category on a budget).
6. Dashboard and report totals exclude other users' data.
7. CSV export contains only the requesting user's rows.
8. Posting a `user` field in a form does not change ownership.
9. **Contributions:** user A cannot see, edit or delete a contribution of user B's goal, and cannot add one to B's goal (ownership comes from `goal__user`).
10. Changing an object's owner after creation is rejected.

## Database and model tests
- Amount 0, negative, more than 2 decimals, or above 99,999,999.99 is rejected.
- Sums such as 0.10 + 0.20 equal exactly 0.30 (no float error).
- Duplicate budget for the same user, month and category raises an error; so do two overall budgets in one month.
- `Budget.month` that is not the first day raises `IntegrityError` (database CHECK) and a form error. **Run on both SQLite and PostgreSQL** (this check has not been run yet).
- Category names `Food` and `food` for the same user and kind are rejected; `Other` as income and `Other` as expense both work; two users can each have `Food`.
- Changing a category's `kind` is rejected.
- Emails `Ali@Example.com` and `ali@example.com` are the same account; stored value is lowercase.
- Deleting a category used by a transaction is blocked (RESTRICT); deleting an unused category also deletes its budgets (CASCADE).
- **Deleting a user succeeds** even though they own categories and transactions (confirms RESTRICT, not PROTECT).
- Income `source` on an expense is rejected.
- Every model that should have `created_at` and `updated_at` has them; `updated_at` changes on `save()`.
- A guard test confirms all money fields are `DecimalField`.

## Date and timezone tests
- A transaction dated today + 30 is accepted; today + 31 is rejected; 1999-12-31 is rejected.
- With the clock at 20:00 UTC (already tomorrow in Karachi), "today" is the Karachi date.
- Upcoming transactions are listed but excluded from monthly totals, all-time balance and budget progress; on their date they are included.
- Contribution dated in the future is rejected. Goal deadline in the past is rejected on create.

## Money, budget and goal rules
- **Balances:** monthly net and all-time recorded net are calculated separately and are both income minus expenses; adding a goal contribution changes neither.
- **Budget status** with a limit of 100.00: spent 79.99 gives Within budget, no alert; 80.00 gives Within budget plus warning; 99.99 shows "99%" not "100%"; 100.00 gives Limit reached; 100.01 gives Over budget with an overspending alert.
- Alert threshold set to 100 gives no separate warning.
- Overall budget counts every expense category; a category budget counts only its category; changing one does not affect the other.
- A new month has no budgets (nothing is copied automatically).
- **Goals:** target 1,000; contributions totalling 1,200 give completion 100% and excess 200; editing or deleting a contribution recalculates both; no withdrawal feature exists.
- Currency: only the six supported codes are accepted; PKR is the default; amounts are never converted. **Currency lock (D27):** changing currency is rejected when the user has a transaction; when only a budget exists; when only a savings goal exists (also an archived one); when only a goal contribution exists. It is allowed when the user has only categories, and allowed again after every transaction, budget, goal and contribution is deleted. The settings form shows the field disabled with an explanation while locked. Another user's records never lock this user's currency.

## Registration tests
- Registering creates the user, a Profile (PKR, 80, light) and (from Phase 7) all default categories, with no duplicates.
- If seeding fails, no user or profile is left behind.
- Running `seed_default_categories` twice creates no duplicates.

## Phase acceptance checklist (summary)
| Phase | Must pass |
|---|---|
| 2 | Documentation consistency audit passed; `DATABASE_DESIGN.md` approved (2026-12-08) |
| 3 | `docs/DESIGN_SYSTEM.md` complete; WCAG AA contrast ratios verified (≥4.5:1 text, ≥3:1 controls); V1 preserved (`docs/design-system-preview.html`); **V2 commercial prototype (`docs/design-system-preview-v2.html`)** browser-inspected & updated, ready for owner Chrome review |
| 4 | Server runs; Tailwind builds; settings split works; timezone is Asia/Karachi; `Budget.month` CHECK enforced on SQLite (**done**, probe test) and PostgreSQL (when available) |
| 5A | **Done (35 tests):** email user creation and login; lowercase and trim; duplicate rejection (exact, different case, DB constraint, no orphan Profile); Profile created with defaults and atomically; six supported currencies; theme choices; alert threshold 1-100 in validation and database; D27 rule (simulated lock); ownership and isolation between two users; admin pages and admin form. Tests use Django's separate in-memory test database, never `db.sqlite3` |
| 5B | Auth tests; password rules; profile edit; email normalization; Profile created with user; currency settings work (lock check exists, finds no records yet) |
| 6 | Dashboard numbers equal database totals (monthly net, all-time net, savings shown separately) |
| 7 | CRUD, filters, category rules, date rules, registration seeding, security tests; currency lock with transactions (categories alone do not lock) |
| 8 | Budget status and alert tests; goal and contribution tests; currency lock with budgets, goals and contributions |
| 9 | Report totals reconcile; CSV correct |
| 10 | Full suite green; security checklist; production smoke test; backup/restore rehearsal |

## UI quality checklist (from `DESIGN_SYSTEM.md` and UI UX Pro Max guidance)
- Text contrast at least 4.5:1 in light and dark themes; control borders ≥3.0:1; visible `2px` keyboard focus on every control
- Status never by color alone: Within budget, Approaching limit, Limit reached, Over budget, Upcoming, Goal complete each have a text label and SVG icon
- SVG icons only, no emoji icons
- Clickable elements show pointer cursor and a hover state (150 ms)
- Reduced-motion preference respected (`prefers-reduced-motion: reduce`)
- Works at 375, 768, 1024 and 1440 px with no horizontal scroll; touch targets ≥44×44 px
- Charts have labels/legends, not color alone, plus a "View as data table" toggle
- Empty, loading, error, and success states implemented for every view

## Production checks (Phase 10)
`DEBUG=False`, HTTPS, secure cookies, secrets from environment, migrations applied to PostgreSQL, static files served, data survives a redeploy, backup restored successfully at least once.


## Emergency demo suites (2026-12-10)
Written, not yet executed by the assistant. Files: `apps/transactions/tests/` (models, services, views, filters, categories), `apps/budgets/tests/test_budgets.py` (status thresholds, calculations, views, ownership), `apps/goals/tests/test_goals.py` (progress, contributions, separation from expenses, ownership), `apps/reports/tests/test_reports.py` (summary, CSV, isolation, formula injection), `apps/core/tests/test_views.py` (dashboard empty state and real figures), `apps/accounts/tests/test_profile.py` (currency lock with real records). Dates are frozen with `apps.core.testing.frozen_today()` (2026-12-15). About 166 test methods in the project.

Manual browser checklist (owner): sign in; add an income and an expense; check dashboard numbers by hand; add a future-dated expense and confirm it shows "Upcoming" and is not in totals; create a budget and push it to 80%, 100% and over; create a goal, add/edit/delete a contribution; open Reports and download the CSV; check Light/Dark and a narrow window.
