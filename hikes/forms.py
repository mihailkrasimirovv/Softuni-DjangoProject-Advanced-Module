from django import forms
from django.utils import timezone

from common.forms import BootstrapFormMixin
from hikes.models import Hike


class HikeForm(BootstrapFormMixin, forms.ModelForm):
    """Форма за планиране на нов преход."""

    class Meta:
        model = Hike
        # organizer и participants се управляват от изгледите, не от формата
        fields = ('title', 'trail', 'start_time', 'meeting_point', 'max_participants', 'notes')
        labels = {
            'start_time': 'Date and time',
            'max_participants': 'Group size limit',
        }
        help_texts = {
            'start_time': 'The hike must be in the future.',
            'max_participants': 'Between 2 and 50 people, including you.',
            'notes': 'Optional – equipment, pace, transport...',
        }
        error_messages = {
            'title': {'required': 'Please give the hike a title.'},
            'max_participants': {
                'min_value': 'A group hike needs at least 2 people.',
                'max_value': 'The group cannot be larger than 50 people.',
            },
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Sunday walk to Boyana waterfall'}),
            'start_time': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
            'meeting_point': forms.TextInput(attrs={'placeholder': 'e.g. Parking lot at the trailhead'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Anything the group should know'}),
        }

    def clean_start_time(self):
        start_time = self.cleaned_data['start_time']

        if start_time < timezone.now():
            raise forms.ValidationError('The date and time cannot be in the past.')

        return start_time


class HikeEditForm(HikeForm):
    """
    Форма за редактиране на преход.
    Наследява HikeForm, но маршрутът вече не може да се сменя.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['trail'].disabled = True
        self.fields['trail'].help_text = 'The trail cannot be changed after the hike is created.'

    def clean_max_participants(self):
        max_participants = self.cleaned_data['max_participants']
        joined = self.instance.participants.count()

        if max_participants < joined:
            raise forms.ValidationError(
                f'{joined} people have already joined – the limit cannot be lower than that.'
            )

        return max_participants
