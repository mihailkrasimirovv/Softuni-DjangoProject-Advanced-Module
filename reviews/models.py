from django.conf import settings
from django.core.validators import MaxValueValidator, MinLengthValidator, MinValueValidator
from django.db import models

from trails.models import Trail


class Review(models.Model):
    """Ревю (оценка и коментар) на потребител за маршрут."""

    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    text = models.TextField(validators=[MinLengthValidator(10)])
    created_at = models.DateTimeField(auto_now_add=True)

    # Връзки много-към-едно
    trail = models.ForeignKey(Trail, on_delete=models.CASCADE, related_name='reviews')
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews',
    )

    class Meta:
        ordering = ['-created_at']
        constraints = [
            # Един потребител може да напише само едно ревю за даден маршрут
            models.UniqueConstraint(fields=['trail', 'author'], name='one_review_per_trail'),
        ]

    def __str__(self):
        return f'{self.author} – {self.trail} ({self.rating}/5)'
