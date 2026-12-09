# DESIGN_SYSTEM — SpendWise

_Status: **Phase 3 deliverable (ready for owner review).** Last updated: 2026-12-08._  
_References: `PROJECT_CONTEXT.md` (D9, D11–D27, T1–T26), `REQUIREMENTS.md` (FR-x, BR-x, NFR), `DATABASE_DESIGN.md`, `ARCHITECTURE.md` (§8), `TESTING.md`._

---

## 1. Purpose, Scope & Design Philosophy

SpendWise is a personal finance web application for university students. Its interface must feel calm, trustworthy, and effortless to scan—never flashy or distracting.

### Visual Direction: Minimalism & Swiss
Per approved decision **D9** and `ARCHITECTURE.md` §8:
- **Clarity first:** Structured grids, clear typographic hierarchy, crisp `1px` borders, and generous whitespace.
- **Restrained fintech aesthetic:** Trustworthy deep blue primary, emerald green for income, and **muted crimson** for overspending/expenses so alerts inform without causing visual panic.
- **Light theme by default** (D9, T16), with full **Dark theme** and **System** preference support (FR-U5).
- **No unnecessary decoration:** No glassmorphism (blurred translucent cards hurt table legibility), no neon gradients, no decorative animations, and **no emoji icons**—only crisp inline SVGs.
- **Never color alone:** Every status (budget health, upcoming transaction, goal completion, currency lock) pairs color with a **text label and an SVG icon**.

> **Design skill availability check (2026-12-08):** The `UI UX Pro Max` skill folder referenced in Phase 1/2 notes was not present in this session's environment or uploaded archive, and no equivalent design-system skill was installed in the Marketplace. This document preserves and builds upon the inspected `UI UX Pro Max` outputs already recorded in `ARCHITECTURE.md` §8, with all color contrast ratios independently verified mathematically for WCAG 2.1 AA compliance.

---

## 2. Design Tokens

All tokens are defined as CSS custom properties (`--sw-*`) in `static/css/tokens.css` (Phase 4) and mapped cleanly to Tailwind CSS utility classes.

### 2.1 Color System (Light Default & Dark Theme)

> **Why `#F8FAFC` instead of pure `#FFFFFF` canvas?** Per `ARCHITECTURE.md` §8, pure-white full-screen backgrounds create glare during long budgeting sessions. Using Slate-50 (`#F8FAFC`) as the page canvas and `#FFFFFF` for elevated cards gives crisp Swiss separation with `1px` borders.

#### Surface, Text & Brand Tokens
| Token Name | Light Mode | Dark Mode | Role / Usage |
|---|---|---|---|
| `--sw-bg-canvas` | `#F8FAFC` | `#0F172A` | Page background behind layout |
| `--sw-bg-surface` | `#FFFFFF` | `#192134` | Cards, panels, tables, modals, sidebar |
| `--sw-bg-subtle` | `#F1F5F9` | `#1E293B` | Table headers, hover rows, secondary wells |
| `--sw-bg-disabled` | `#E2E8F0` | `#243047` | Disabled inputs (e.g., locked currency field) |
| `--sw-border-subtle` | `#E2E8F0` | `#2D3A52` | Card borders, dividers, table row rules |
| `--sw-border-control` | `#64748B` | `#64748B` | Form input, select & checkbox borders (≥3:1 contrast) |
| `--sw-text-primary` | `#0F172A` | `#F1F5F9` | Headings, KPI figures, table primary text |
| `--sw-text-secondary` | `#475569` | `#CBD5E1` | Labels, descriptions, secondary table cells |
| `--sw-text-muted` | `#64748B` | `#94A3B8` | Helper text, timestamps, placeholders |
| `--sw-primary` | `#1E40AF` | `#2563EB` | Primary CTA buttons, active nav accent |
| `--sw-primary-hover` | `#1D4ED8` | `#1D4ED8` | Hover state for primary buttons |
| `--sw-primary-text` | `#1E40AF` | `#60A5FA` | Text links, active navigation labels |
| `--sw-primary-soft` | `#EFF6FF` | `#172554` | Active nav background, "Upcoming" badge fill |
| `--sw-focus-ring` | `#1E40AF` | `#60A5FA` | `2px` keyboard focus outline (`offset: 2px`) |

#### Semantic Financial & Status Tokens
| Token Name | Light Mode | Dark Mode | Role / Usage |
|---|---|---|---|
| `--sw-income-fg` | `#047857` | `#34D399` | Income amounts, positive trend text |
| `--sw-income-bg` | `#ECFDF5` | `#0B2E26` | Income badge / pill surface |
| `--sw-income-badge-fg` | `#065F46` | `#6EE7B7` | Income badge text & icon |
| `--sw-danger-fg` | `#9F2B2B` | `#E28080` | **Muted red** for overspending, expenses, destructive links |
| `--sw-danger-bg` | `#FDF2F2` | `#351B1F` | Muted red alert & "Over budget" badge fill |
| `--sw-danger-badge-fg` | `#8B2626` | `#F2A2A2` | "Over budget" badge text & icon |
| `--sw-danger-solid` | `#9F2B2B` | `#9F2B2B` | Destructive confirm button background (with `#FFFFFF` text) |
| `--sw-warning-fg` | `#B45309` | `#FBBF24` | Approaching-limit (80%) icon & progress bar |
| `--sw-warning-bg` | `#FFFBEB` | `#33250B` | Warning alert & "Approaching limit" / "Limit reached" fill |
| `--sw-warning-badge-fg` | `#92400E` | `#FCD34D` | Warning & "Limit reached" badge text |
| `--sw-upcoming-fg` | `#1E40AF` | `#93C5FD` | "Upcoming" future-transaction text & icon |
| `--sw-upcoming-bg` | `#EFF6FF` | `#172554` | "Upcoming" badge background |

#### Verified WCAG 2.1 AA Contrast Matrix
All pairs below were mathematically checked against WCAG 2.1 thresholds (**≥ 4.5:1** for normal text, **≥ 3.0:1** for non-text UI borders):

| Foreground / Background Pair | Light Ratio | Dark Ratio | Standard |
|---|---|---|---|
| Primary text on Card surface | **17.85:1** (`#0F172A`/`#FFFFFF`) | **14.65:1** (`#F1F5F9`/`#192134`) | AAA / AA |
| Secondary text on Card surface | **7.58:1** (`#475569`/`#FFFFFF`) | **10.81:1** (`#CBD5E1`/`#192134`) | AAA / AA |
| Muted text on Canvas | **4.55:1** (`#64748B`/`#F8FAFC`) | **6.96:1** (`#94A3B8`/`#0F172A`) | AA |
| Primary button text (`#FFFFFF` on Primary) | **8.72:1** (`#1E40AF`) | **5.17:1** (`#2563EB`) | AA |
| Primary text link on Card surface | **8.72:1** (`#1E40AF`/`#FFFFFF`) | **6.31:1** (`#60A5FA`/`#192134`) | AA |
| Income text on Card surface | **5.48:1** (`#047857`/`#FFFFFF`) | **8.35:1** (`#34D399`/`#192134`) | AA |
| Income badge text on Income fill | **7.29:1** (`#065F46`/`#ECFDF5`) | **9.61:1** (`#6EE7B7`/`#0B2E26`) | AAA / AA |
| Muted red text on Card surface | **7.36:1** (`#9F2B2B`/`#FFFFFF`) | **5.83:1** (`#E28080`/`#192134`) | AA |
| Muted red badge text on Danger fill | **7.97:1** (`#8B2626`/`#FDF2F2`) | **7.88:1** (`#F2A2A2`/`#351B1F`) | AAA / AA |
| Warning badge text on Warning fill | **6.84:1** (`#92400E`/`#FFFBEB`) | **10.33:1** (`#FCD34D`/`#33250B`) | AA / AAA |
| Upcoming badge text on Upcoming fill | **8.01:1** (`#1E40AF`/`#EFF6FF`) | **7.46:1** (`#93C5FD`/`#172554`) | AAA / AA |
| Input border (`#64748B`) on Card surface | **4.76:1** | **3.37:1** | ≥ 3.0:1 UI |

---

### 2.2 Category Palette & SVG Icon Set (`core/defaults.py`)

Category colors are stored as 7-character hex codes (`#RRGGBB`) and icons as string keys from a fixed list in `core/defaults.py`. Every default category uses an accessible, distinguishable color and a crisp inline SVG icon (20×20px in lists, 16×16px in badges).

#### Default Categories (seeded at registration, BR-1 / T4)
| Kind | Default Name | Hex Color | Icon Key |
|---|---|---|---|
| `expense` | Food | `#C2410C` | `utensils` |
| `expense` | Transport | `#1D4ED8` | `bus` |
| `expense` | Books | `#6D28D9` | `book-open` |
| `expense` | Rent | `#0F766E` | `home` |
| `expense` | Entertainment | `#BE185D` | `film` |
| `expense` | Health | `#9F2B2B` | `heart-pulse` |
| `expense` | Other | `#475569` | `tag` |
| `income` | Allowance | `#047857` | `wallet` |
| `income` | Salary | `#1E40AF` | `briefcase` |
| `income` | Freelance | `#0E7490` | `laptop` |
| `income` | Gift | `#7C3AED` | `gift` |
| `income` | Other | `#475569` | `plus-circle` |

#### User-Selectable Category Icon Keys (Fixed SVG Library)
`utensils`, `bus`, `book-open`, `home`, `film`, `heart-pulse`, `tag`, `wallet`, `briefcase`, `laptop`, `gift`, `plus-circle`, `shopping-bag`, `coffee`, `zap`, `wifi`, `graduation-cap`, `piggy-bank`.  
*(All rendered as Heroicons/Lucide-style 1.75px-stroke inline SVGs with `aria-hidden="true"` when paired with a text label.)*

---

### 2.3 Typography & Number Formatting

- **Primary Font Family:** `'IBM Plex Sans', 'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif`
- **Weights Loaded:** `400` (Regular), `500` (Medium), `600` (SemiBold), `700` (Bold)
- **Tabular Numerals (Mandatory for Financial Data):**
  Apply `.tabular-nums` (`font-variant-numeric: tabular-nums lining-nums;`) to **every** monetary amount, percentage, date column, and pagination counter so columns align vertically like a ledger.

#### Type Scale
| Token / Role | Size (`rem` / `px`) | Line Height | Weight | Tracking | Usage |
|---|---|---|---|---|---|
| `display-kpi` | `1.75rem` / `28px` | `1.2` (`34px`) | `700` | `-0.02em` | Dashboard primary KPI figures |
| `h1-page` | `1.5rem` / `24px` | `1.25` (`30px`) | `600` | `-0.015em` | Page title (`Dashboard`, `Budgets`) |
| `h2-section` | `1.125rem` / `18px` | `1.35` (`24px`) | `600` | `-0.01em` | Card headers, modal titles |
| `h3-card` | `0.9375rem` / `15px` | `1.4` (`21px`) | `600` | `0` | Sub-card titles, goal names |
| `body` | `0.875rem` / `14px` | `1.5` (`21px`) | `400` | `0` | Default body, table rows, form inputs |
| `body-medium` | `0.875rem` / `14px` | `1.5` (`21px`) | `500` | `0` | Form labels, nav links, table headings |
| `caption` | `0.75rem` / `12px` | `1.4` (`17px`) | `500` | `0.01em` | Badges, helper text, KPI subtitles |
| `overline` | `0.6875rem` / `11px` | `1.3` (`14px`) | `600` | `0.06em` | Uppercase table column headers, section labels |

#### Currency Display Rules (T11, BR-13)
Always formatted with thousands separators, exactly 2 decimal places (`ROUND_HALF_UP`), and the Profile's chosen currency—never converted:
- **PKR (default):** `Rs 12,500.00`
- **USD:** `$12,500.00`
- **EUR:** `€12,500.00`
- **GBP:** `£12,500.00`
- **AED:** `AED 12,500.00`
- **SAR:** `SAR 12,500.00`

Negative net balance format: `-Rs 1,250.00` (sign before symbol/code, colored with `--sw-danger-fg`).

---

### 2.4 Spacing, Grid, Border Radius & Elevation

- **Base Grid Unit:** `4px` (`0.25rem`). Major layout rhythm uses multiples of `8px` (`16px`, `24px`, `32px`).
- **Spacing Scale:** `4px` (`1`), `8px` (`2`), `12px` (`3`), `16px` (`4`), `20px` (`5`), `24px` (`6`), `32px` (`8`), `48px` (`12`).
- **Border Radius (Swiss discipline — crisp, never bubbly):**
  - Inputs, buttons, nav items: `6px` (`rounded-md`)
  - Cards, tables, alerts, modals: `8px` (`rounded-lg`)
  - Status pills / badges: `9999px` (`rounded-full`)
  - Progress bars: `9999px` (`rounded-full`), height `8px`
- **Elevation (Borders over Shadows):**
  - Default cards: `1px solid var(--sw-border-subtle)` + `0 1px 2px rgba(15, 23, 42, 0.04)` (Light) / `none` (Dark).
  - Dropdowns & Modals: `1px solid var(--sw-border-subtle)` + `0 10px 25px -5px rgba(15, 23, 42, 0.15)`.

### 2.5 Motion & Reduced Motion
- **Interactive hover/focus transitions:** `150ms cubic-bezier(0.2, 0, 0, 1)` on background-color, border-color, and color only.
- **Progress bar width transitions:** `250ms ease-out` on initial load.
- **No scroll-reveal animations, no parallax, no bouncing counters.**
- **Reduced Motion Rule:**
  ```css
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
      animation-duration: 0.01ms !important;
      transition-duration: 0.01ms !important;
    }
  }
  ```
  And in JavaScript for Chart.js: if `window.matchMedia('(prefers-reduced-motion: reduce)').matches`, set `animation: false` on all chart instances.

---

## 3. Responsive Breakpoints & Application Shell

### 3.1 Breakpoints (NFR)
| Target Width | Breakpoint | Layout Behavior |
|---|---|---|
| **375px** (Mobile) | `< 768px` (base) | Single-column stack; compact top header (`56px`); fixed bottom nav (`64px`, 5 items); tables switch to mobile transaction cards; `16px` page padding |
| **768px** (Tablet) | `md` (`≥ 768px`) | Top header + slide-over drawer sidebar; 2-column KPI grid; full data tables with comfortable padding; `24px` page padding |
| **1024px** (Laptop) | `lg` (`≥ 1024px`) | Persistent `240px` left sidebar + `64px` top utility bar; 2- or 3-column chart/budget grids |
| **1440px** (Desktop) | `xl` (`≥ 1280px`) | Full `240px` sidebar + main container (`max-w-[1200px]`); 5-card KPI row (or 3+2 hierarchy); `32px` page padding |

> **Zero horizontal overflow rule:** Tested at `375px`, `768px`, `1024px`, and `1440px`. Long descriptions truncate gracefully or wrap (`break-words`), and wide tables convert to stacked cards below `768px`.

### 3.2 Navigation Architecture (T25)

#### Desktop Persistent Sidebar (`240px` width)
Top-to-bottom order:
1. **Brand Mark:** SpendWise logo SVG + wordmark (`SpendWise`)
2. **Primary Navigation (6 items):**
   - `Dashboard` (`/`) — `layout-dashboard` icon
   - `Transactions` (`/transactions/`) — `arrow-left-right` icon
   - `Categories` (`/categories/`) — `tag` icon
   - `Budgets` (`/budgets/`) — `pie-chart` icon
   - `Savings Goals` (`/goals/`) — `piggy-bank` icon
   - `Reports` (`/reports/`) — `bar-chart-3` icon
3. **Bottom Account Area:**
   - `Settings & Profile` (`/settings/`) — `settings` icon
   - User email (truncated with tooltip) + `Log out` POST button (CSRF-protected, never GET)

#### Top Utility Bar (`64px` desktop / `56px` mobile)
- Left: Mobile menu/brand (mobile) or Page Title + Breadcrumb (desktop)
- Right:
  - Quick primary action (`+ Add Transaction`, hidden on auth pages)
  - Quick Theme Toggle button (`Light` / `Dark` / `System` shortcut or direct Sun/Moon toggle synced to Profile)
  - Active Currency Pill (read-only badge e.g. `PKR · Asia/Karachi` so the user always knows their unit & timezone)

#### Mobile Bottom Navigation Bar (`< 768px`, 5 items max)
Touch targets `≥ 48×48px` (exceeds `44px` minimum):
1. `Dashboard`
2. `Transactions`
3. `Budgets`
4. `Goals`
5. `More` (opens slide-up/drawer menu with `Categories`, `Reports`, `Settings & Profile`, and `Log out`)

#### Authentication Shell
Centered single card (`max-width: 420px`) on `--sw-bg-canvas` with SpendWise brand header above the card, theme toggle in the top-right corner, and clean footer note (`Timezone: Asia/Karachi · Default currency: PKR`).

---

## 4. Reusable Component Library

Each component maps directly to a Django template partial under `templates/components/` (created in Phase 4+).

### 4.1 Buttons (`_button.html`)
All buttons have `cursor: pointer`, `min-height: 44px` on mobile (`40px` desktop dense actions, `44px` minimum for primary touch controls), visible focus ring, and disabled loading state (`disabled` + inline SVG spinner + `"Saving..."`).

| Variant | Light Style | Dark Style | Usage |
|---|---|---|---|
| **Primary** | Fill `#1E40AF`, text `#FFFFFF`, hover `#1D4ED8` | Fill `#2563EB`, text `#FFFFFF`, hover `#1D4ED8` | Submit forms, `+ Add Transaction`, `Create Budget`, `Export CSV` |
| **Secondary** | Fill `#FFFFFF`, border `1px solid #CBD5E1`, text `#0F172A`, hover `#F1F5F9` | Fill `#192134`, border `1px solid #334155`, text `#F1F5F9`, hover `#1E293B` | Cancel, Edit, View as table, Filter reset |
| **Ghost** | Transparent, text `#475569`, hover `#F1F5F9` | Transparent, text `#CBD5E1`, hover `#1E293B` | Table row edit icon, pagination arrows, dismiss toast |
| **Danger (Muted Red)** | Fill `#9F2B2B`, text `#FFFFFF`, hover `#8B2626` | Fill `#9F2B2B`, text `#FFFFFF`, hover `#B91C1C` | Delete confirmation modal action only |
| **Danger Outline** | Border `1px solid #9F2B2B`, text `#9F2B2B`, hover `#FDF2F2` | Border `1px solid #E28080`, text `#E28080`, hover `#351B1F` | Secondary delete triggers |

### 4.2 Form Controls (`_form_field.html`)
- **Label:** Always visible above input (`14px`, `font-weight: 500`, `margin-bottom: 6px`), explicitly linked via `for="{{ field.id_for_label }}"`. Required fields show a clean `*` with `aria-hidden="true"` and helper text.
- **Input / Select:** `min-height: 44px`, padding `10px 12px`, `1px solid var(--sw-border-control)`, radius `6px`, background `--sw-bg-surface`.
- **Money Input (`Decimal`):** Left-aligned fixed prefix badge showing the user's currency code/symbol (`Rs`, `$`, etc.), right-aligned or left-aligned `tabular-nums` input (`inputmode="decimal"`, `step="0.01"`, `min="0.01"`, `max="99999999.99"`).
- **Date Input:** Native `<input type="date">` with inline helper showing valid bounds (e.g., `2000-01-01 to 30 days ahead (PKT)` for transactions; `No future dates` for contributions).
- **Segmented Toggle (Transaction Kind):** Two-option accessible radio group (`Expense` | `Income`) with clear active indicator (`Expense` active uses muted red border/tint; `Income` active uses green border/tint; `Kind` is read-only when editing a `Category`).
- **Locked / Read-Only Field (D27 Currency Lock):** Renders disabled `<select>` with `--sw-bg-disabled` surface + inline lock banner below (`lock` SVG icon + `"Currency is locked while you have transactions, budgets, or savings goals. Delete all financial records to change currency."`).
- **Inline Validation Error:** Border changes to `--sw-danger-fg`, error text renders directly below with `alert-circle` SVG icon and `aria-describedby` linking input to error message.

### 4.3 Cards & KPI Stat Cards (`_stat_card.html`, `_card.html`)
- **Standard Card:** `--sw-bg-surface`, `1px solid var(--sw-border-subtle)`, `rounded-lg`, `padding: 20px` (mobile) / `24px` (desktop). Header has title on left, optional action/toggle on right.
- **KPI Stat Card:**
  - Top row: Overline/caption label (`Monthly Net Balance`) + small muted icon badge.
  - Middle row: Large `28px` bold `tabular-nums` formatted figure (`Rs 14,200.00`).
  - Bottom row: 1-line clarifying caption (`Counted through today (PKT)` or `Separate from expenses & net balance`).

### 4.4 Status Badges & Pills (`_badge.html`)
Every badge uses `inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium` and **always includes an SVG icon + text label**:

| Status | Badge Text | Icon | Light Colors (Text / BG) | Dark Colors (Text / BG) |
|---|---|---|---|---|
| **Within budget** (`spent < amount` & `< threshold`) | `Within budget` | `check-circle` | `#065F46` / `#ECFDF5` | `#6EE7B7` / `#0B2E26` |
| **Approaching limit** (`spent >= threshold%` & `< amount`) | `Approaching limit` | `alert-triangle` | `#92400E` / `#FFFBEB` | `#FCD34D` / `#33250B` |
| **Limit reached** (`spent == amount`) | `Limit reached` | `minus-circle` | `#92400E` / `#FFFBEB` | `#FCD34D` / `#33250B` |
| **Over budget** (`spent > amount`) | `Over budget` | `alert-octagon` | `#8B2626` / `#FDF2F2` | `#F2A2A2` / `#351B1F` |
| **Upcoming transaction** (`date > today`) | `Upcoming` | `clock` | `#1E40AF` / `#EFF6FF` | `#93C5FD` / `#172554` |
| **Goal complete** (`saved >= target`) | `Goal complete` | `award` | `#065F46` / `#ECFDF5` | `#6EE7B7` / `#0B2E26` |
| **Archived goal** (`is_archived = True`) | `Archived` | `archive` | `#475569` / `#F1F5F9` | `#CBD5E1` / `#1E293B` |
| **Income kind** | `Income` | `arrow-down-left` | `#065F46` / `#ECFDF5` | `#6EE7B7` / `#0B2E26` |
| **Expense kind** | `Expense` | `arrow-up-right` | `#8B2626` / `#FDF2F2` | `#F2A2A2` / `#351B1F` |

### 4.5 Progress Bars (`_progress_bar.html`)
- Track: `8px` tall, `--sw-bg-subtle`, `rounded-full`.
- Fill rules:
  - **Budgets:**
    - `< alert_threshold` (default `< 80%`): `--sw-primary` (`#1E40AF` / `#3B82F6`)
    - `>= alert_threshold` and `< 100%`: `--sw-warning-fg` (`#B45309` / `#FBBF24`)
    - `== 100%`: `--sw-warning-fg` (`#B45309` / `#FBBF24`)
    - `> 100%`: `--sw-danger-fg` (`#9F2B2B` / `#E28080`); **bar width capped visually at `100%`** while numeric label displays the **true rounded-down percentage** (e.g., `124%`) and exact overage (`Over by Rs 1,200.00`).
    - Values between `99.01%` and `99.99%` round **down** to `99%` (T10) so `100%` never shows before `spent == amount`.
  - **Savings Goals:**
    - Width and displayed percentage capped at `100%` (`min(100, floor(saved / target * 100))`).
    - When `saved > target`, fill uses `--sw-income-fg` and a separate inline callout displays `Excess saved: Rs X.XX` (D16).

### 4.6 Data Tables & Responsive Cards (`_table.html`)
- **Desktop (`≥ 768px`):** Clean horizontal-rule table (`1px solid var(--sw-border-subtle)` between rows, no vertical cell grid lines), `11px` uppercase column headers (`--sw-text-muted`, `--sw-bg-subtle`), `14px` body rows (`min-height: 48px`), hover row highlight (`--sw-bg-subtle`), amounts right-aligned in `tabular-nums`.
- **Mobile (`< 768px`):** Each row renders as a compact bordered card:
  - Line 1: Category dot/icon + Category name (left) | Formatted amount in `tabular-nums` (right)
  - Line 2: Description / Source (left) | Date + `Upcoming` badge if applicable (right)
  - Line 3: Payment method pill (left) | `Edit` / `Delete` `44px`-tap buttons (right)
- **Pagination:** Previous / Page `X of Y` / Next bar with `44×44px` touch buttons.

### 4.7 Alerts, Toasts & Confirmation Modals
- **Django Messages Banner (`_messages.html`):** Dismissible inline alert at top of main content with SVG icon + text + close button (`aria-label="Dismiss notification"`).
- **Delete Confirmation Modal (`_confirm_modal.html`):**
  - Explicit title, consequence explanation, `Cancel` (Secondary) and `Confirm Delete` (Danger Muted Red) buttons, focus-trapped, Escape closes.
  - **Category Delete variants (D20, T12):**
    - *In use by transactions:* Delete button is replaced by a clear `Blocked` notice (`"Cannot delete 'Food' because 14 transactions use it. Reassign or delete those transactions first."`).
    - *Unused, has budgets:* Warns explicitly: `"Deleting 'Entertainment' will also permanently delete 2 associated budget(s)."`
  - **Savings Goal Delete:** Warns `"Deleting this goal will also permanently delete all N recorded contributions. Consider archiving instead."` with an `Archive Goal` alternative button.

### 4.8 Chart Components (Chart.js)
All charts live inside a card with a header containing:
1. Chart title + time period subtitle
2. **`View as table` / `View as chart` toggle button** (`aria-pressed="false"`, toggles a hidden-by-default accessible `<table>` with exact `Decimal`-formatted values—mandatory per NFR & `TESTING.md`).

Chart styling tokens:
- Grid lines: `#E2E8F0` (light) / `#2D3A52` (dark), dashed (`borderDash: [4, 4]`)
- Tick font: `IBM Plex Sans`, `12px`, `--sw-text-muted`
- Tooltips: High-contrast surface, rounded `6px`, showing exact formatted currency (`Rs 4,500.00`)
- Color + pattern differentiation:
  - **Spending Trend (Line):** Solid `#1E40AF` (light) / `#60A5FA` (dark) with point markers (`circle`, `radius: 4`) and soft translucent area fill (`rgba(30, 64, 175, 0.08)`).
  - **Category Breakdown (Horizontal Bar):** Uses each category's stored `Category.color` hex with value labels at bar ends.
  - **Income vs. Expenses (Grouped Bar):** Income `#047857` (light) / `#34D399` (dark); Expenses `#9F2B2B` (light) / `#E28080` (dark); always accompanied by legend labels (`Income`, `Expenses`).

---

## 5. UI States Matrix (Empty, Loading, Error, Success)

Every screen explicitly accounts for all four states:

| State | Visual Pattern | Exact Behavior / Copy Guidelines |
|---|---|---|
| **Empty (First-time / No data)** | Centered bordered well (`border-dashed`), `40×40px` muted SVG icon, 1-line title, 1-line beginner-friendly hint, 1 Primary CTA button | - **Transactions:** `"No transactions yet"` → `"Record your first income or expense to start tracking."` + `+ Add Transaction`<br>- **Filtered Search Empty:** `"No matching transactions"` → `"Try clearing one or more filters."` + `Reset Filters`<br>- **Upcoming:** `"No upcoming transactions"` → `"Transactions dated up to 30 days ahead appear here until their date arrives."`<br>- **Budgets (new month):** `"No budgets set for December 2026"` → `"Budgets are created per month so you stay in control."` + `+ Create Overall Budget`<br>- **Goals:** `"No savings goals yet"` → `"Set a target for books, fees, or an emergency fund."` + `+ New Savings Goal`<br>- **Contributions:** `"No contributions recorded yet"` + `+ Add Contribution`<br>- **Reports:** `"Not enough data for this period"` + `Add Transaction` |
| **Loading** | CSS pulse skeleton (`--sw-bg-subtle`, disabled under `prefers-reduced-motion`) matching card/row dimensions; submit buttons show spinner + `"Saving..."` + `disabled` | Prevents double-submission of financial forms (`POST`) and avoids layout shift while Chart.js fetches JSON endpoints. |
| **Error (Validation / Server)** | Form-level danger banner (`"Please fix the errors below."`) + per-field red border & icon message; chart error falls back to `"Could not load chart. View data table below."`; dedicated `404.html` and `500.html` pages | Cross-user access returns `404` without leaking record existence (SR-2). |
| **Success** | Top dismissible success banner (`--sw-income-bg`, `check-circle` icon) | Example: `"Expense of Rs 450.00 saved."`, `"Budget updated for December 2026."`, `"Goal archived."` |

---

## 6. Page Wireframes & Screen Specifications

### 6.1 Authentication Pages (`accounts`)
- **Login (`/accounts/login/`):**
  - Email (`email`, lowercase normalized on submit — no username field, T5)
  - Password (`password` with show/hide toggle button, `44px` tap target)
  - Primary CTA: `Log in`
  - Links: `Forgot password?` | `Create an account`
- **Register (`/accounts/register/`):**
  - Email, First name (optional), Last name (optional), Password, Confirm password
  - Helper note: `"Your account starts with PKR currency and default student categories (customizable anytime before adding records)."`
  - Primary CTA: `Create account`
- **Password Change & Reset:** Standard Django auth views styled inside the centered `420px` Swiss card with inline field errors and confirmation banners.

### 6.2 Dashboard (`dashboard`)
```
+-------------------------------------------------------------------+
| Header: Dashboard        [ < Dec 2026 > ]   [+ Add Transaction]   |
+-------------------------------------------------------------------+
| KPI Strip (5 cards; 2+3 or 5-col desktop, 1-col mobile):          |
| [1. Monthly Income]  [2. Monthly Expenses]  [3. Monthly Net Bal.] |
| [4. All-Time Recorded Net Balance]  [5. Saved Toward Goals*]      |
|   *Caption: "Shown separately; not counted as an expense"         |
+-------------------------------------------------------------------+
| Main Grid (12 cols desktop):                                      |
| [ Spending Trend (Line Chart + Table toggle)       (7 cols) ]     |
| [ Budget Status Snapshot (Overall + top categories)(5 cols) ]     |
+-------------------------------------------------------------------+
| [ Category Breakdown (H-Bar + Table) (6 cols) ]                   |
| [ Income vs Expenses (Grouped Bar + Table) (6 cols) ]             |
+-------------------------------------------------------------------+
| [ Recent Transactions (latest 5 counted)           (7 cols) ]     |
| [ Upcoming Transactions (dated > today, not totaled)(5 cols)]     |
+-------------------------------------------------------------------+
```
- **Critical rule visibility:** `Monthly Net Balance` and `All-Time Recorded Net Balance` are always two distinct cards with explicit subtitles (`"Selected month (counted)"` vs. `"All counted dates through today"`). `Saved Toward Goals` clearly states `"Separate from expenses & net balance"`.

### 6.3 Transactions & Categories (`transactions`)
- **Transactions List (`/transactions/`):**
  - Filter bar (collapsible on mobile): Search input, Kind (`All` / `Income` / `Expense`), Category dropdown, Payment Method, Date From / To, `Show Upcoming only` toggle, `Reset`.
  - Summary bar for active view: Counted total vs. Upcoming count pill (never mixed into totals).
  - Table (desktop) / Stacked cards (mobile) with `Upcoming` badge (`clock` icon) on future-dated rows.
  - Pagination footer.
- **Add / Edit Transaction (`/transactions/add/`, `/transactions/<id>/edit/`):**
  - Segmented Kind selector (`Expense` / `Income`) — changing Kind dynamically filters the Category dropdown to matching kind (`expense` vs. `income`) and shows/hides the `Income Source` field (T7).
  - Amount (with currency prefix), Date (`2000-01-01` to `today + 30 days`), Category, Payment Method (defaults to `Cash`, T15), Description, Income Source (only when Kind = `Income`).
- **Category Manager (`/categories/`):**
  - Split cleanly into two tabs or sections: **Expense Categories** and **Income Categories**.
  - Each row shows: Color swatch + SVG icon + Category Name + Transaction count + Budget count + `Rename / Edit` + `Delete`.
  - Edit form shows `Kind` as a **read-only locked badge** (`"Category type cannot be changed after creation"`, D21).
  - Delete triggers RESTRICT check (if transactions > 0, explains why blocked) or CASCADE warning (if unused and budgets > 0).

### 6.4 Budgets (`budgets`)
- **Budgets Overview (`/budgets/`):**
  - Month selector (`< Prev Month | Dec 2026 | Next Month >`, bounded `2000-01` to `+12 months`, T9) + `+ Create Budget` CTA.
  - **Independent Rule Banner (subtle info):** `"Overall and category budgets are tracked independently — category budgets do not need to add up to your overall limit."` (D14)
  - **Overall Monthly Budget Hero Card:** Full-width card showing Limit, Total Counted Expenses (all categories), Remaining / Over by amount, Status badge (`Within budget`, `Approaching limit`, `Limit reached`, `Over budget`), and progress bar.
  - **Category Budgets Grid (2 cols tablet, 3 cols desktop):** One card per budgeted expense category with category icon/color, spent vs. limit, status badge, rounded-down %, and Edit / Delete buttons.
  - **Create / Edit Budget Form:** Month (`YYYY-MM` picker normalized to day 1), Type (`Overall Monthly Budget` or specific `Expense Category`), Limit Amount. Duplicate `(user, month, category)` shows clear inline error.

### 6.5 Savings Goals & Contributions (`goals`)
- **Goals List (`/goals/`):**
  - Filter tabs: `Active Goals` | `Archived Goals` + `+ New Savings Goal`.
  - Summary KPI strip: `Total Saved Across Goals` + `Active Goals Count`.
  - Goal Cards (2 cols desktop): Goal name, Target vs. Saved (`tabular-nums`), Deadline pill (if set), Progress bar (capped at `100%`), `Goal complete` badge + separate **`Excess saved: Rs X.XX`** pill when `saved > target` (D16), plus `View & Contribute` button.
- **Goal Detail & Contributions (`/goals/<id>/`):**
  - Goal header card with `Edit Goal`, `Archive / Unarchive`, and `Delete Goal` (warns about deleting contributions).
  - Inline or modal `+ Add Contribution` form (Amount + Date `<= today`, T8). Hidden/disabled with info notice when `is_archived = True` (T17).
  - **No withdrawal action anywhere** (D16 / BR-10).
  - Contributions ledger table with `Edit` and `Delete` actions on every contribution row.

### 6.6 Reports & Analytics (`reports`)
- **Reports Page (`/reports/`):**
  - Top bar: Month / Multi-month range selector (`Last 3 months`, `Last 6 months`, `Last 12 months`, or specific month) + Primary CTA **`Export CSV`** (with `download` SVG icon).
  - **Monthly Financial Summary Card:** Income, Expenses, Monthly Net Balance, All-Time Recorded Net Balance, and Total Goal Contributions (kept in its own clearly separated row).
  - **Section 1: Spending Breakdown by Category** — Horizontal Bar Chart + synchronized data table (Category, Count, Amount, % of Expenses).
  - **Section 2: Income vs. Expenses** — Grouped Bar Chart + synchronized monthly comparison table.
  - **Section 3: Multi-Month Spending Trend** — Line Chart + synchronized trend table.

### 6.7 Settings & Profile (`accounts/settings/`)
- Clean 2-column or stacked settings sections:
  1. **Profile Information:** Lowercase login email (read-only display with note `"Used for sign-in"`), First name, Last name, `Save Profile` button.
  2. **Financial Preferences:**
     - **Currency** (`PKR`, `USD`, `EUR`, `GBP`, `AED`, `SAR`): When `Profile.can_change_currency()` is `False`, renders disabled with lock icon and D27 explanation; when `True`, warns `"Changing currency updates display labels only — existing numbers are not converted."`
     - **Budget Alert Threshold:** Numeric input `1–100%` (default `80%`) with explanation (`"Show an approaching-limit warning at this percentage; set to 100 to warn only when limit is reached."`).
  3. **Appearance:** Radio card selector for `Light (Default)`, `Dark`, and `System (Match device)`.
  4. **Security:** Link/card to `Change Password`.

---

## 7. Accessibility & Acceptance Checklist (Phase 3 Gate)

Before Phase 3 is marked approved and Phase 4 begins, the static preview and design tokens must satisfy every item from `REQUIREMENTS.md` (NFR) and `TESTING.md`:
- [x] **Color contrast:** All text pairs verified `≥ 4.5:1`; interactive control borders `≥ 3.0:1` in both Light and Dark themes.
- [x] **No color-only status:** Every status badge and chart includes text labels/icons/table fallbacks.
- [x] **Typography & numbers:** IBM Plex Sans defined; `tabular-nums` enforced on all money, percentages, and date columns.
- [x] **Iconography:** Inline SVG icons only; zero emoji icons.
- [x] **Focus & keyboard navigation:** Visible `2px` focus ring (`outline-offset: 2px`), skip-to-content link, semantic landmarks (`<header>`, `<nav>`, `<main>`).
- [x] **Touch targets & responsiveness:** `≥ 44×44px` interactive tap targets on mobile; verified layout behavior at `375px`, `768px`, `1024px`, and `1440px` with zero horizontal scroll.
- [x] **Reduced motion:** `@media (prefers-reduced-motion: reduce)` disables CSS transitions and Chart.js animations.
- [ ] **Owner visual approval:** Owner reviews `docs/design-system-preview-v2.html` in Google Chrome (Light & Dark modes, desktop & mobile widths, all 6 screens) and approves Phase 3.

---

## 8. Phase 4 Implementation Handoff Notes

1. **Tailwind Integration:** Use `django-tailwind-cli` (no Node.js required, per `ARCHITECTURE.md` §6). Map `--sw-*` CSS custom properties in `static/css/input.css` so light and dark themes switch via `<html class="dark">` without duplicating component markup.
2. **Prevent Theme Flash (FOUC):** Add a tiny inline `<script>` in `templates/base.html` `<head>` before stylesheets that reads the server-rendered `data-theme-preference` attribute (`light` / `dark` / `system`) and applies `.dark` immediately if needed.
3. **Interactive V2 Prototype:** Open `docs/design-system-preview-v2.html` directly in Google Chrome (preserved V1 reference remains at `docs/design-system-preview.html`) to inspect the commercial fintech dashboard, asymmetric hero balance layout, interactive charts, and all six screens before writing any Django code.
