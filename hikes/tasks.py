"""Асинхронни задачи (Celery) за преходите."""

from datetime import timedelta

from celery import shared_task
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.utils import timezone

from hikes.models import Hike


@shared_task
def notify_organizer(hike_id, participant_id):
    """Уведомява организатора, че нов човек се е записал за прехода."""
    hike = Hike.objects.filter(pk=hike_id).first()
    participant = get_user_model().objects.filter(pk=participant_id).first()

    if hike is None or participant is None:
        return 'Hike or participant not found'

    send_mail(
        subject=f'New participant for "{hike.title}"',
        message=(
            f'{participant.username} has just joined your hike "{hike.title}".\n'
            f'Free spots left: {hike.free_spots}.'
        ),
        from_email=None,
        recipient_list=[hike.organizer.email],
    )
    return f'Organizer of hike {hike_id} notified'


@shared_task
def send_hike_reminders():
    """
    Периодична задача (Celery beat, всеки ден в 18:00):
    напомня на участниците за преходите през следващите 24 часа.
    """
    now = timezone.now()
    hikes = Hike.objects.filter(start_time__gte=now, start_time__lte=now + timedelta(days=1))

    sent = 0
    for hike in hikes:
        emails = []
        for participant in hike.participants.all():
            emails.append(participant.email)

        if emails:
            start = timezone.localtime(hike.start_time).strftime('%d.%m.%Y %H:%M')

            send_mail(
                subject=f'Reminder: "{hike.title}" is coming up',
                message=f'Your hike starts at {start}.\nMeeting point: {hike.meeting_point}.',
                from_email=None,
                recipient_list=emails,
            )
            sent += 1

    return f'Reminders sent for {sent} hike(s)'
