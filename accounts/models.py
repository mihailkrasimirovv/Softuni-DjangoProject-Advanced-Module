from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse

from common.validators import validate_image_size


class AppUser(AbstractUser):
    """Разширява вградения потребител на Django с допълнителни полета."""

    email = models.EmailField(
        unique=True,
        error_messages={'unique': 'A user with this email already exists.'},
    )
    city = models.CharField(max_length=50, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        validators=[validate_image_size],
    )

    @property
    def display_name(self):
        """Пълното име, а ако липсва – потребителското име."""
        return self.get_full_name() or self.username

    def get_absolute_url(self):
        return reverse('profile-detail', kwargs={'pk': self.pk})
