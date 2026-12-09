# REQUIREMENTS

_Last updated: 2026-12-08 (Phase 3 complete, awaiting approval)._ Priority: **M** = must, **S** = should, **C** = could.

## Functional requirements

### Users (FR-U)
| ID | Requirement | P |
|---|---|---|
| FR-U1 | Register with email and password; email is stored lowercase (BR-16) | M |
| FR-U2 | Log in and log out securely | M |
| FR-U3 | Change password; reset forgotten password (console email in dev) | M |
| FR-U4 | View and edit profile | M |
| FR-U5 | Preferences: currency (PKR default; PKR, USD, EUR, GBP, AED, SAR; locked while the user has financial records, BR-13), alert threshold, theme (light default, dark, system) | S |

### Dashboard (FR-D)
| ID | Requirement | P |
|---|---|---|
| FR-D1 | Show, for the selected month: total income, total expenses and **monthly net balance** | M |
| FR-D1b | Show the **all-time recorded net balance** separately from the monthly one (BR-4) | M |
| FR-D2 | Show "saved toward goals" separately; it is never subtracted again as an expense (BR-5) | S |
| FR-D3 | Monthly spending overview | M |
| FR-D4 | Interactive charts (trend, category breakdown, income vs expenses) | M |
| FR-D5 | Recent transactions, upcoming transactions and budget status | S |

### Transactions (FR-T)
| ID | Requirement | P |
|---|---|---|
| FR-T1 | Add, edit, delete expenses | M |
| FR-T2 | Add, edit, delete income, with income source | M |
| FR-T3 | Categories: defaults copied to each user at registration, plus user-created (BR-1) | M |
| FR-T4 | Description, date, payment method | M |
| FR-T5 | Search and filter by text, date range, category, kind, payment method | M |
| FR-T6 | Paginated transaction history | M |
| FR-T7 | Manage categories: create, rename, delete. Kind cannot change; names unique ignoring case; a category used by any transaction cannot be deleted (BR-15) | M |
| FR-T8 | Dates up to 30 days ahead are allowed and shown as "Upcoming" until their date arrives (BR-3) | M |

### Budgets (FR-B)
| ID | Requirement | P |
|---|---|---|
| FR-B1 | Monthly overall budget | M |
| FR-B2 | Category budgets, independent of the overall budget (BR-6) | M |
| FR-B3 | Spending progress per budget | M |
| FR-B4 | Warning when spending reaches the alert threshold (default 80%) but is still below the limit | M |
| FR-B5 | Status labels: **Within budget** (below 100%), **Limit reached** (exactly 100%), **Over budget** (above 100%); overspending alert when Over budget (BR-8) | M |
| FR-B6 | Only one budget per user, month and category; only one overall budget per user and month | M |
| FR-B7 | Budgets are created manually each month; no automatic copying in v1 (BR-7) | M |

### Reports (FR-R)
| ID | Requirement | P |
|---|---|---|
| FR-R1 | Monthly financial summary | M |
| FR-R2 | Spending breakdown by category | M |
| FR-R3 | Income versus expenses | M |
| FR-R4 | Spending trends over several months | S |
| FR-R5 | Download report as CSV | S |
| FR-R6 | Download report as PDF | C |

### Savings goals (FR-G)
| ID | Requirement | P |
|---|---|---|
| FR-G1 | Create, edit, delete (or archive) goals: name, target, optional deadline | S |
| FR-G2 | Record contributions and show progress | S |
| FR-G3 | Edit and delete contributions (BR-11) | S |
| FR-G4 | Contributions may exceed the target; completion shows at most 100% and the excess is shown separately (BR-12) | S |
| FR-G5 | No withdrawals in v1 (BR-10) | S |

## Business rules (BR)
These are the owner-approved rules. Every other document must agree with this table.

| ID | Rule |
|---|---|
| BR-1 | Default categories are copied to each user during registration. |
| BR-2 | Savings-goal contributions are separate from ordinary transactions. |
| BR-3 | A transaction date may be from 2000-01-01 up to 30 days in the future (Asia/Karachi "today"). Future-dated rows are "Upcoming" and count in totals only once their date arrives. |
| BR-4 | The dashboard shows monthly net balance and all-time recorded net balance separately. Net balance = income - expenses. |
| BR-5 | Savings contributions are displayed separately and are not deducted again as expenses. |
| BR-6 | Overall and category budgets are independent. |
| BR-7 | Budgets are created manually each month in v1. |
| BR-8 | Budget status: below 100% Within budget; exactly 100% Limit reached; above 100% Over budget. |
| BR-9 | A warning is shown when spending reaches the user's alert threshold (default 80%) and is still below 100%. |
| BR-10 | Savings withdrawals are excluded from v1. |
| BR-11 | Contributions can be edited or deleted. |
| BR-12 | Contributions may exceed the target; completion is capped at 100% and the excess is shown separately. |
| BR-13 | Supported currencies: PKR, USD, EUR, GBP, AED, SAR. PKR is the default. No automatic conversion in v1. **Currency lock (D27, approved):** currency cannot be changed while the user has any transaction, budget, savings goal or goal contribution; it can be changed again once all of them are deleted. Categories alone do not lock it. |
| BR-14 | Timezone is Asia/Karachi. |
| BR-15 | A category's kind cannot change after creation. Category names are unique ignoring case (per user and kind). A category used by a transaction cannot be deleted; deleting an unused category also deletes its budgets. |
| BR-16 | Emails are trimmed and stored in lowercase. |
| BR-17 | Money amounts are greater than 0, have at most 2 decimals and are at most 99,999,999.99. |

## Security requirements (SR)
| ID | Requirement |
|---|---|
| SR-1 | Every financial record belongs to exactly one user: directly through `user`, or for a contribution through its goal |
| SR-2 | Every view and query is filtered by the logged-in user; another user's object returns 404 |
| SR-3 | A category assigned to a transaction must belong to the same user and match the transaction kind; a budget category must belong to the user and be an expense category |
| SR-4 | All financial input validated on the backend (positive amounts, valid dates, limits) |
| SR-5 | Monetary values use `Decimal`; no floating-point arithmetic |
| SR-6 | Django authentication, CSRF protection, password hashing and session security enabled |
| SR-7 | Secrets (secret key, database URL) kept in environment variables, never committed |
| SR-8 | Production uses HTTPS, `DEBUG=False`, and a persistent PostgreSQL database |
| SR-9 | Automated tests prove cross-user access is blocked |
| SR-10 | Owner fields (`user`, and a contribution's goal) and a category's kind cannot be changed after creation |

## Non-functional requirements (NFR)
- **Usability:** clear hierarchy, helpful empty states, consistent design system (`docs/DESIGN_SYSTEM.md`). Status is never shown by color alone (text label and icon too).
- **Responsive:** works at 375, 768, 1024 and 1440 px widths.
- **Accessibility:** text contrast at least 4.5:1, visible keyboard focus, labelled form fields, charts never rely on color alone, `prefers-reduced-motion` respected, touch targets at least 44 px.
- **Performance:** pages load quickly on student hardware and slow networks; no heavy front-end frameworks.
- **Maintainability:** modular Django apps, readable code, documented decisions.
- **Cost:** free or near-free tools only.
- **Localization:** timezone Asia/Karachi; English interface; six supported currencies.

## Out of scope for v1
Currency conversion, bank syncing, multi-user shared budgets, mobile native apps, paid third-party APIs, savings withdrawals, recurring or auto-copied budgets, archiving of categories.
