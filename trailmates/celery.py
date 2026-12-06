"""Настройка на Celery за проекта."""

import os

from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trailmates.settings')

app = Celery('trailmates')

# Чете всички настройки от settings.py, които започват с CELERY_
app.config_from_object('django.conf:settings', namespace='CELERY')

# Намира файловете tasks.py във всички приложения
app.autodiscover_tasks()
