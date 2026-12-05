from django import forms

from common.forms import BootstrapFormMixin
from reviews.models import Review

RATING_CHOICES = [
    (5, '5 – Excellent'),
    (4, '4 – Good'),
    (3, '3 – Average'),
    (2, '2 – Poor'),
    (1, '1 – Terrible'),
]


class ReviewForm(BootstrapFormMixin, forms.ModelForm):
    """Форма за писане и редактиране на ревю."""

    class Meta:
        model = Review
        # trail и author се задават в изгледа
        fields = ('rating', 'text')
        labels = {'text': 'Your review'}
        help_texts = {'text': 'At least 10 characters.'}
        error_messages = {
            'text': {'required': 'Please write a few words about the trail.'},
        }
        widgets = {
            'rating': forms.Select(choices=RATING_CHOICES),
            'text': forms.Textarea(attrs={'rows': 4, 'placeholder': 'How was the trail?'}),
        }
