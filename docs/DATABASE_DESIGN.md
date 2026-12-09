# DATABASE_DESIGN

_Status: **Phase 2 final design, APPROVED on 2026-12-08.** Last updated 2026-12-08. Rule IDs (BR-x, SR-x) refer to `REQUIREMENTS.md`; decision IDs (D-x, T-x) refer to `PROJECT_CONTEXT.md`._

## Design rules
1. **One owner per financial row.** Category, Transaction, Budget and SavingsGoal have a direct `user` foreign key. **GoalContribution has no `user` column**: its owner is always `goal.user` (D25).
2. **Every query filters by the owner** (`for_user(user)`). For contributions that means `filter(goal__user=user)`.
3. **Money** uses `DecimalField(max_digits=12, decimal_places=2)`. Never `float`.
4. **Owner fields never change after creation** (T14). A category's `kind` never changes either (D21).
5. **Time:** `TIME_ZONE = "Asia/Karachi"`, `USE_TZ = True`. "Today" always means `timezone.localdate()` (D19).
6. **Timestamps:** Category, Transaction, Budget, SavingsGoal and GoalContribution all have `created_at` and `updated_at` through one shared abstract base model `core.TimeStampedModel` (D26). Change rows with `save()`, not `QuerySet.update()`, otherwise `updated_at` is not refreshed.

## Relationships
```
User ──1:1── Profile
User ──1:N── Category
User ──1:N── Transaction ──N:1── Category          (on_delete = RESTRICT)
User ──1:N── Budget      ──N:1── Category          (on_delete = CASCADE; NULL category = overall budget)
User ──1:N── SavingsGoal ──1:N── GoalContribution  (owner of a contribution = goal.user)
```

## What happens on delete
| Deleting | Result |
|---|---|
| A user | Everything the user owns is deleted (Profile, Categories, Transactions, Budgets, Goals, Contributions). `RESTRICT` (not `PROTECT`) is what makes this work: a category is only blocked by transactions that are **not** being deleted in the same operation. |
| A category | **Blocked** while any transaction uses it. If unused, it is deleted and **its budgets are deleted with it** (the screen must say how many budgets will go). |
| A savings goal | Its contributions are deleted with it (the screen must say so; archiving is the safe alternative). |
| A transaction, budget or contribution | Only that row. |

## Tables

### accounts.User (custom model, `AbstractUser`)
| Field | Type | Notes |
|---|---|---|
| email | EmailField(254), unique | Login field (`USERNAME_FIELD`). Stored **trimmed and fully lowercase** (D22). |
| first_name, last_name | CharField, optional | |
| username | removed (`username = None`) | Email is the only identifier. `REQUIRED_FIELDS = []`. |
| password, is_active, date_joined, ... | from AbstractUser | Django hashes passwords. |
- Constraint: `UniqueConstraint(Lower("email"), name="uniq_user_email_ci")` as a second safety net next to `unique=True`.
- Lowercasing happens in `UserManager.create_user()`, in `User.save()` and in the register/login forms, so every path is covered.

### accounts.Profile (1:1 with User)
| Field | Type | Notes |
|---|---|---|
| user | OneToOne -> User | CASCADE |
| currency | CharField(3), default `PKR` | Choices: PKR, USD, EUR, GBP, AED, SAR (D18). Display label only; **no conversion**. |
| alert_threshold | PositiveSmallIntegerField, default 80 | Percent. CHECK between 1 and 100. |
| theme | CharField, default `light` | Choices: light, dark, system (D9: light is the default). |
- Created automatically with the user (see "Registration").
- **Currency lock (D27, approved).** Currency changes are blocked while the user has **any** transaction, budget, savings goal (archived or not) or goal contribution. If all of those are deleted, changing currency is allowed again. Categories alone do not lock currency. Reason: with no conversion, switching PKR to USD would silently relabel old amounts. Checked by `Profile.can_change_currency()` (looks for rows in Transaction, Budget, SavingsGoal and GoalContribution via `goal__user`); the settings form disables the field with an explanation, and `Profile.clean()` rejects the change. Until those models exist (Phases 7-8) the check simply finds nothing.

### transactions.Category (extends TimeStampedModel)
| Field | Type | Notes |
|---|---|---|
| user | FK -> User | CASCADE; every category has an owner (D10) |
| name | CharField(60) | Trimmed, inner spaces collapsed, not blank |
| kind | CharField | `income` / `expense`. **Cannot change after creation** (D21). CHECK kind in the two values. |
| color | CharField(7) | Hex such as `#1E40AF`, validated; used by charts |
| icon | CharField(30) | Name from a fixed list in `core/defaults.py` |
- Constraint: `UniqueConstraint(Lower("name"), "user", "kind", name="uniq_category_user_kind_name_ci")`. Names are unique **ignoring case, per user and per kind** (T4: the default list has "Other" for both income and expense, so uniqueness cannot span kinds).
- `kind` immutability: `Category.save()` raises an error if an existing row's `kind` differs from the saved value; edit forms show kind read-only; admin shows it read-only. Never use `QuerySet.update(kind=...)`.
- Default categories copied at registration. Expense: Food, Transport, Books, Rent, Entertainment, Health, Other. Income: Allowance, Salary, Freelance, Gift, Other. Colors and icons for each live in `core/defaults.py`.

### transactions.Transaction (extends TimeStampedModel)
| Field | Type | Notes |
|---|---|---|
| user | FK -> User | CASCADE |
| kind | CharField | `income` / `expense`. CHECK kind in the two values. Always equal to `category.kind`. |
| amount | Decimal(12,2) | CHECK amount > 0. Application range 0.01 to 99,999,999.99 (T2). |
| date | DateField | Application rule: 2000-01-01 up to **today + 30 days** (D12, T3). |
| description | CharField(200), blank | |
| category | FK -> Category | **RESTRICT** (D20). Required. |
| payment_method | CharField, default `cash` | cash / card / bank transfer / mobile wallet / other |
| source | CharField(100), blank | Income source label |
- CHECK `source_only_for_income`: `kind = 'income' OR source = ''` (T7).
- Indexes: (user, date), (user, kind, date), (user, category, date).
- Application rules (`clean()` and forms): `category.user == user`, `category.kind == kind`, date range, amount range. These cannot be database constraints because they span tables or depend on today's date. Because a category's `kind` and owner never change, the match stays true forever.
- A transaction dated after today is **Upcoming**: listed, but not counted in any total until its date arrives (T1).

### budgets.Budget (extends TimeStampedModel)
| Field | Type | Notes |
|---|---|---|
| user | FK -> User | CASCADE |
| month | DateField | **Must be the first day of the month**: `CheckConstraint(condition=Q(month__day=1), name="budget_month_is_first_day")` (D23) |
| category | FK -> Category, null | **CASCADE** (D20). NULL = the overall monthly budget. |
| amount | Decimal(12,2) | CHECK amount > 0; same application range as transactions |
- No duplicates (two constraints, because SQL treats NULLs as different from each other):
  1. `UniqueConstraint(user, month, category)` with condition `category IS NOT NULL`;
  2. `UniqueConstraint(user, month)` with condition `category IS NULL`.
- Application rules: category belongs to the user and has kind `expense`; `month` between 2000-01-01 and the first day of the month 12 months ahead (T9).
- Overall and category budgets are **independent** (D14): no rule links them and category budgets need not add up to the overall one.
- Created manually each month (D15). Spent, percentage and status are **calculated**, never stored.
- Django note: the keyword is `condition=` in current Django (older versions called it `check=`). The Django version is pinned in Phase 4. **Not yet run**: confirm in Phase 4 that this `month__day` CHECK migrates on both SQLite and PostgreSQL. Fallback if SQLite refuses it: keep the rule in `clean()` plus `save()` normalisation, and add the CHECK for PostgreSQL only.

### goals.SavingsGoal (extends TimeStampedModel)
| Field | Type | Notes |
|---|---|---|
| user | FK -> User | CASCADE |
| name | CharField(100) | Not blank |
| target_amount | Decimal(12,2) | CHECK > 0 |
| deadline | DateField, null | Application rule: today or later when set or changed (T13) |
| is_archived | BooleanField, default False | |
- Index: (user, is_archived).

### goals.GoalContribution (extends TimeStampedModel)
| Field | Type | Notes |
|---|---|---|
| goal | FK -> SavingsGoal | CASCADE |
| amount | Decimal(12,2) | CHECK > 0 |
| date | DateField | Application rule: 2000-01-01 up to today, no future dates (T8) |
- **No `user` column** (D25). A read-only Python property `contribution.user` returns `goal.user` for convenience; it is not a database field.
- Index: (goal, date).
- Contributions can be edited and deleted (D16). Withdrawals do not exist in v1. A contribution can push the total above the target; that is allowed. Adding contributions to an archived goal is blocked.
- Contributions are **not** transactions (D11).

## Calculation rules
All money is `Decimal`. Totals use `Sum()` in the database or `Decimal` in Python. Rounding: `ROUND_HALF_UP` to 2 places.

| Number | Rule |
|---|---|
| Counted transactions | Only rows with `date <= today` (T1). Upcoming rows join the totals on their date. |
| Monthly income, expenses | Counted rows with a date inside the selected month. |
| **Monthly net balance** | Monthly income - monthly expenses. |
| **All-time recorded net balance** | All counted income - all counted expenses. Shown separately from the monthly figure (D13). |
| Saved toward goals | Sum of contributions. Shown **separately**; never subtracted from net balances and never counted as an expense (D13). |
| Category budget spent | Counted expenses of that category in that month. |
| Overall budget spent | **All** counted expenses in that month, whether or not they have a category budget. |
| Budget status | Exact `Decimal` comparison of spent and amount, no rounding: spent < amount **Within budget**; spent = amount **Limit reached**; spent > amount **Over budget** (D17). |
| Warning alert | Spent >= `alert_threshold`% of amount **and** still below the amount. (A threshold of 100 means no separate warning; "Limit reached" covers it.) |
| Displayed percentage | Rounded **down** to a whole number, so 100% is never shown before the limit is truly reached. Over budget shows the real value (for example 124%); only the bar is capped visually. |
| Goal saved | Sum of that goal's contributions. |
| Goal completion % | `min(100, saved / target × 100)`, rounded down. |
| Goal excess | `max(0, saved - target)`, displayed separately (D16). |
| Goal complete | `saved >= target`. |

### Currency display (T11)
Uses the Profile currency. PKR `Rs 12,500.00`, USD `$12,500.00`, EUR `€12,500.00`, GBP `£12,500.00`, AED `AED 12,500.00`, SAR `SAR 12,500.00`. Thousands separators, always 2 decimals. No conversion anywhere.

## Registration (one database transaction)
Creating a user also creates, in the same `transaction.atomic()` block, the user's Profile and (from Phase 7, when the Category model exists) a copy of the default categories (T6). If any step fails, nothing is saved. Phase 7 also adds an idempotent management command `seed_default_categories` for users created before Category existed.

## Where each rule is enforced
| Rule | Database | Application layer |
|---|---|---|
| Amount > 0 | CHECK | Validators, forms |
| Amount upper limit, 2 decimals | Column type | Validators, forms |
| Budget month is day 1 | CHECK (D23) | Form normalises, `clean()` |
| One budget per user, month, category | 2 UniqueConstraints | Form error message |
| Category unique per user and kind, ignoring case | UniqueConstraint on Lower(name) | `clean()` trims and collapses spaces |
| Email unique, lowercase | unique + Lower(email) constraint | Manager, `save()`, forms |
| Category kind never changes | none | `Category.save()`, read-only form and admin, test |
| Category or budget category belongs to the user | none | `clean()`, form querysets |
| Category kind equals transaction kind | none | `clean()`, forms, test |
| Budget category is an expense category | none | `clean()`, forms |
| Transaction date within allowed window | none (depends on today) | `clean()`, forms |
| Income source only on income | CHECK | `clean()` |
| Contribution owner = goal owner | no column to disagree | Queries use `goal__user` |
| Category in use cannot be deleted | FK RESTRICT | Friendly error message |
| Owner never changes | none | Forms exclude `user`; no code reassigns it; test |
| Currency cannot change while financial records exist (D27) | none (spans tables) | `Profile.can_change_currency()`, form, `Profile.clean()`, test |
All writes go through ModelForms or service functions that call `full_clean()` first (T18), so the shell and admin follow the same rules.

## Production persistence
- SQLite file lives on the developer's machine only.
- Production uses PostgreSQL through a `DATABASE_URL` environment variable. **No financial data on a host's temporary disk.**
- Free-tier PostgreSQL may have no backups: plan a manual `pg_dump` routine and the CSV export as a safety net (see `ARCHITECTURE.md` section 9).

## Migration order (by phase)
Phase 5: `accounts` (User, Profile). Phase 7: `transactions` (Category, Transaction). Phase 8: `budgets`, `goals`.

## Review status
**Phase 2 approved on 2026-12-08.** Resolved: D10, D11, future-date rule (D12), all corrections D20-D26, currency lock D27. The supervisor also approved T1 (future transactions count only from their date), T4 (category uniqueness per user and kind, ignoring case) and T10 (exact budget calculations). No open design questions remain.
Only item still to prove by running code: the `Budget.month` CHECK on SQLite and PostgreSQL (Phase 4).
