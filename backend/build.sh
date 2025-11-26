#!/usr/bin/env bash
set -o errexit
echo 'Building...'
pip install --upgrade pip
pip install -r requirements-render.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py createcachetable || true
python create_test_user.py || true
echo 'Build complete!'
