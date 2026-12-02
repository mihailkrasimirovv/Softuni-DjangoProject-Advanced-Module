from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from accounts.models import AppUser
from common.forms import BootstrapFormMixin


class RegisterForm(BootstrapFormMixin, UserCreationForm):
    """Форма за регистрация."""

    class Meta:
        model = AppUser
        fields = ('username', 'email', 'city')
        labels = {'city': 'City (optional)'}
        help_texts = {
            'username': 'Letters, digits and @/./+/-/_ only.',
            'email': 'We will send you a welcome message.',
        }
        error_messages = {
            'username': {'unique': 'This username is already taken.'},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['username'].widget.attrs['placeholder'] = 'e.g. mountain_fan'
        self.fields['email'].widget.attrs['placeholder'] = 'you@example.com'
        self.fields['city'].widget.attrs['placeholder'] = 'e.g. Sofia'
        self.fields['password1'].widget.attrs['placeholder'] = 'Password'
        self.fields['password2'].widget.attrs['placeholder'] = 'Repeat the password'

        self.fields['password1'].help_text = 'At least 8 characters and not only digits.'
        self.fields['password2'].label = 'Repeat password'
        self.fields['password2'].help_text = ''


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    """Форма за вход."""

    error_messages = {
        'invalid_login': 'Wrong username or password. Please try again.',
        'inactive': 'This account is inactive.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['username'].widget.attrs['placeholder'] = 'Username'
        self.fields['password'].widget.attrs['placeholder'] = 'Password'


class ProfileEditForm(BootstrapFormMixin, forms.ModelForm):
    """Форма за редактиране на профила. Потребителското име не може да се променя."""

    class Meta:
        model = AppUser
        fields = ('username', 'email', 'first_name', 'last_name', 'city', 'bio', 'avatar')
        labels = {
            'bio': 'About me',
            'avatar': 'Profile picture',
        }
        help_texts = {
            'username': 'The username cannot be changed.',
            'bio': 'Up to 500 characters.',
            'avatar': 'JPG or PNG, up to 2 MB.',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'First name'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last name'}),
            'city': forms.TextInput(attrs={'placeholder': 'e.g. Sofia'}),
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell others about yourself...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Изключено поле – показва се, но стойността му не може да се смени
        self.fields['username'].disabled = True
