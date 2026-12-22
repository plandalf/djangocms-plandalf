#!/bin/sh
set -eu
export DJANGO_SETTINGS_MODULE=tests.settings
python -m django makemigrations djangocms_plandalf --check --dry-run
python -m django test tests
ruff check .
ruff format --check .
