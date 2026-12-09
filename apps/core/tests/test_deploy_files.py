"""Vercel deployment files: the CSS is built before static files are collected, dependencies are
found at the project root, and secrets / local databases stay out of Git."""
import json
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

ROOT = Path(settings.BASE_DIR)


class VercelFilesTests(SimpleTestCase):
    def test_build_command_builds_tailwind_before_collecting_static_files(self):
        command = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))["buildCommand"]
        self.assertIn("manage.py tailwind build", command)
        self.assertIn("manage.py collectstatic", command)
        self.assertLess(command.index("tailwind build"), command.index("collectstatic"))

    def test_root_requirements_point_at_the_production_list(self):
        lines = [
            line.strip()
            for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        self.assertEqual(lines, ["-r requirements/prod.txt"])
        prod = (ROOT / "requirements" / "prod.txt").read_text(encoding="utf-8")
        for needed in ("-r base.txt", "dj-database-url", "psycopg", "whitenoise"):
            self.assertIn(needed, prod)

    def test_secrets_databases_and_build_output_are_ignored_by_git(self):
        ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        for pattern in (".env", ".env.*", "*.sqlite3", "venv/", ".venv/", "static/css/tailwind.css", ".vercel/"):
            self.assertIn(pattern, ignored)
        self.assertIn("!.env.example", ignored)
