from django import forms

from common.forms import BootstrapFormMixin
from trails.models import Region, Tag, Trail

MAX_EASY_TRAIL_KM = 25


class TrailForm(BootstrapFormMixin, forms.ModelForm):
    """Форма за създаване и редактиране на маршрут."""

    class Meta:
        model = Trail
        # Собственикът (owner) се задава автоматично в изгледа
        fields = (
            'name', 'region', 'difficulty', 'length_km', 'elevation_gain_m',
            'description', 'tags', 'photo',
        )
        labels = {
            'name': 'Trail name',
            'length_km': 'Length (km)',
            'elevation_gain_m': 'Elevation gain (m)',
        }
        help_texts = {
            'name': 'Must start with a capital letter.',
            'description': 'At least 20 characters.',
            'photo': 'Optional. JPG or PNG, up to 2 MB.',
        }
        error_messages = {
            'name': {
                'unique': 'A trail with this name already exists.',
                'required': 'Please enter a name for the trail.',
            },
            'length_km': {
                'min_value': 'The trail must be at least 0.5 km long.',
            },
            'region': {
                'required': 'Please choose a region.',
            },
        }
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Seven Rila Lakes loop'}),
            'length_km': forms.NumberInput(attrs={'placeholder': 'e.g. 12.5', 'step': '0.1'}),
            'elevation_gain_m': forms.NumberInput(attrs={'placeholder': 'e.g. 600'}),
            'description': forms.Textarea(
                attrs={'rows': 5, 'placeholder': 'Describe the route, the views, the water sources...'}
            ),
            'tags': forms.CheckboxSelectMultiple(),
        }

    def clean(self):
        """Проверка, която зависи от две полета едновременно."""
        cleaned_data = super().clean()

        difficulty = cleaned_data.get('difficulty')
        length_km = cleaned_data.get('length_km')

        if difficulty == Trail.Difficulty.EASY and length_km and length_km > MAX_EASY_TRAIL_KM:
            self.add_error(
                'difficulty',
                f'A trail longer than {MAX_EASY_TRAIL_KM} km cannot be marked as easy.',
            )

        return cleaned_data


class TrailFilterForm(BootstrapFormMixin, forms.Form):
    """Форма за търсене, филтриране и подреждане на списъка с маршрути."""

    SORT_CHOICES = [
        ('newest', 'Newest first'),
        ('name', 'Name (A–Z)'),
        ('shortest', 'Shortest first'),
        ('longest', 'Longest first'),
        ('rating', 'Best rated'),
    ]

    search = forms.CharField(
        required=False,
        max_length=50,
        widget=forms.TextInput(attrs={'placeholder': 'Search by name...'}),
    )
    region = forms.ModelChoiceField(
        queryset=Region.objects.all(),
        required=False,
        empty_label='All regions',
    )
    difficulty = forms.ChoiceField(
        choices=[('', 'Any difficulty')] + Trail.Difficulty.choices,
        required=False,
    )
    tag = forms.ModelChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        empty_label='All tags',
    )
    sort = forms.ChoiceField(choices=SORT_CHOICES, required=False)
