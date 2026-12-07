web: python manage.py migrate && python manage.py collectstatic --noinput && gunicorn trailmates.wsgi
worker: celery -A trailmates worker --beat --loglevel=info
