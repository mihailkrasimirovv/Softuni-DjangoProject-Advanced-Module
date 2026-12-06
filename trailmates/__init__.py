# Зарежда Celery заедно с Django, за да работят задачите (@shared_task)
from .celery import app as celery_app

__all__ = ('celery_app',)
