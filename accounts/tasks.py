"""Асинхронни задачи (Celery) за потребителите."""

from celery import shared_task
from django.contrib.auth import get_user_model
from django.core.mail import send_mail


@shared_task
def send_welcome_email(user_id):
    """Изпраща приветствен имейл след регистрация."""
    user = get_user_model().objects.filter(pk=user_id).first()

    if user is None:
        return 'User not found'

    send_mail(
        subject='Welcome to TrailMates!',
        message=(
            f'Hello {user.username},\n\n'
            'Thank you for joining TrailMates. '
            'You can now add trails, plan hikes and write reviews.\n\n'
            'See you on the trail!'
        ),
        from_email=None,  # използва DEFAULT_FROM_EMAIL
        recipient_list=[user.email],
    )
    return f'Welcome email sent to {user.email}'
