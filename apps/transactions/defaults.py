"""Default categories copied to every user (DATABASE_DESIGN.md, Categories)."""

# (name, color, icon)
DEFAULT_EXPENSE_CATEGORIES = [
    ("Food", "#B45309", "tag"),
    ("Transport", "#1E40AF", "tag"),
    ("Books", "#6D28D9", "tag"),
    ("Rent", "#9F2B2B", "tag"),
    ("Entertainment", "#BE185D", "tag"),
    ("Health", "#0F766E", "tag"),
    ("Other", "#64748B", "tag"),
]
DEFAULT_INCOME_CATEGORIES = [
    ("Allowance", "#047857", "tag"),
    ("Salary", "#1E40AF", "tag"),
    ("Freelance", "#0F766E", "tag"),
    ("Gift", "#BE185D", "tag"),
    ("Other", "#64748B", "tag"),
]
# Palette offered when a user creates their own category.
COLOR_CHOICES = [
    "#1E40AF", "#047857", "#B45309", "#9F2B2B", "#6D28D9",
    "#BE185D", "#0F766E", "#64748B", "#0369A1", "#A16207",
]
