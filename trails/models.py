from decimal import Decimal

from django.conf import settings
from django.core.validators import MinLengthValidator, MinValueValidator
from django.db import models
from django.db.models import Avg
from django.urls import reverse

from common.validators import validate_capitalized, validate_image_size


class Region(models.Model):
    """Планина / район, в който се намира маршрутът."""

    name = models.CharField(max_length=50, unique=True, validators=[validate_capitalized])

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Tag(models.Model):
    """Етикет за маршрут – напр. „waterfall“, „family friendly“."""

    name = models.CharField(max_length=30, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Trail(models.Model):
    """Туристически маршрут."""

    class Difficulty(models.TextChoices):
        EASY = 'easy', 'Easy'
        MODERATE = 'moderate', 'Moderate'
        HARD = 'hard', 'Hard'

    name = models.CharField(
        max_length=80,
        unique=True,
        validators=[MinLengthValidator(3), validate_capitalized],
    )
    description = models.TextField(validators=[MinLengthValidator(20)])
    length_km = models.DecimalField(
        max_digits=5,
        decimal_places=1,
        validators=[MinValueValidator(Decimal('0.5'))],
    )
    elevation_gain_m = models.PositiveIntegerField(default=0)
    difficulty = models.CharField(
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.EASY,
    )
    photo = models.ImageField(upload_to='trails/', blank=True, validators=[validate_image_size])
    created_at = models.DateTimeField(auto_now_add=True)

    # Връзки много-към-едно
    region = models.ForeignKey(Region, on_delete=models.PROTECT, related_name='trails')
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='trails',
    )
    # Връзка много-към-много
    tags = models.ManyToManyField(Tag, blank=True, related_name='trails')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('trail-detail', kwargs={'pk': self.pk})

    def average_rating(self):
        """Средна оценка от ревютата или None, ако няма ревюта."""
        return self.reviews.aggregate(average=Avg('rating'))['average']
