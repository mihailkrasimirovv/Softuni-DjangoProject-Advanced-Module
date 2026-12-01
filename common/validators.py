"""Общи валидатори, които се използват от няколко приложения."""

from django.core.exceptions import ValidationError

MAX_IMAGE_SIZE_MB = 2


def validate_capitalized(value):
    """Текстът трябва да започва с главна буква."""
    if not value[0].isupper():
        raise ValidationError('The name must start with a capital letter.')


def validate_image_size(image):
    """Снимката не може да е по-голяма от MAX_IMAGE_SIZE_MB мегабайта."""
    if image.size > MAX_IMAGE_SIZE_MB * 1024 * 1024:
        raise ValidationError(f'The image must be smaller than {MAX_IMAGE_SIZE_MB} MB.')
