#!/usr/bin/env python
"""Django's command-line utility (SpendWise)."""
import os
import sys


def main():
    # Default to the local development settings. Production sets
    # DJANGO_SETTINGS_MODULE=config.settings.prod in its environment.
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Is your virtual environment activated "
            "and are the requirements installed? (See README.md)"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
