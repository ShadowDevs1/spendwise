"""Design tokens must match docs/DESIGN_SYSTEM.md and the hero must stay navy."""
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

TOKENS = (Path(settings.BASE_DIR) / "assets" / "css" / "tokens.css").read_text(encoding="utf-8")
LIGHT, DARK = TOKENS.split(".dark {")


class TokenTests(SimpleTestCase):
    def test_light_values(self):
        for name, value in {
            "--sw-bg-canvas": "#F8FAFC", "--sw-primary": "#1E40AF",
            "--sw-income-fg": "#047857", "--sw-danger-fg": "#9F2B2B",
        }.items():
            self.assertIn(f"{name}: {value};", LIGHT)

    def test_dark_values(self):
        for name, value in {
            "--sw-bg-canvas": "#0F172A", "--sw-bg-surface": "#192134",
            "--sw-income-fg": "#34D399", "--sw-danger-fg": "#E28080",
        }.items():
            self.assertIn(f"{name}: {value};", DARK)

    def test_hero_is_not_overridden_in_dark_block(self):
        self.assertIn("--sw-hero-bg: linear-gradient(135deg, #0F172A 0%, #172554 100%);", LIGHT)
        self.assertNotIn("--sw-hero", DARK)
