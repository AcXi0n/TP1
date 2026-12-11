#!/usr/bin/env bash
set -o errexist

pip install -r requirements.txt

python manage.py collectstatic --no-input

pyton manage.py migrate
pyton manage.py createsuperuser --no-input || true