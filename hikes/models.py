from django.conf import settings
from django.core.validators import MaxValueValidator, MinLengthValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

from trails.models import Trail


class Hike(models.Model):
    """Организиран групов преход по даден маршрут."""

    title = models.CharField(max_length=80, validators=[MinLengthValidator(5)])
    start_time = models.DateTimeField()
    meeting_point = models.CharField(max_length=120)
    max_participants = models.PositiveSmallIntegerField(
        default=10,
        validators=[MinValueValidator(2), MaxValueValidator(50)],
    )
    notes = models.TextField(blank=True)

    # Връзки много-към-едно
    trail = models.ForeignKey(Trail, on_delete=models.CASCADE, related_name='hikes')
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='organized_hikes',
    )
    # Връзка много-към-много
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='joined_hikes',
    )

    class Meta:
        ordering = ['start_time']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('hike-detail', kwargs={'pk': self.pk})

    @property
    def free_spots(self):
        return max(0, self.max_participants - self.participants.count())

    @property
    def is_full(self):
        return self.free_spots == 0

    @property
    def is_past(self):
        return self.start_time < timezone.now()
