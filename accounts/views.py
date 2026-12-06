from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, TemplateView, UpdateView

from accounts.forms import LoginForm, ProfileEditForm, RegisterForm
from accounts.models import AppUser
from accounts.tasks import send_welcome_email


class RegisterView(CreateView):
    """Регистрация. След успех потребителят влиза автоматично."""

    form_class = RegisterForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        response = super().form_valid(form)

        login(self.request, self.object)
        send_welcome_email.delay(self.object.pk)  # асинхронна задача
        messages.success(self.request, 'Welcome! Your account was created.')

        return response


class AppLoginView(LoginView):
    """Вход в системата."""

    form_class = LoginForm
    template_name = 'accounts/login.html'


class DashboardView(LoginRequiredMixin, TemplateView):
    """Лична страница – моите маршрути и преходи."""

    template_name = 'accounts/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # предстоящите преходи, за които съм се записал (без тези, които организирам)
        joined_hikes = user.joined_hikes.filter(start_time__gte=timezone.now())
        joined_hikes = joined_hikes.exclude(organizer=user)

        context['my_trails'] = user.trails.all()
        context['organized_hikes'] = user.organized_hikes.all()
        context['joined_hikes'] = joined_hikes
        context['review_count'] = user.reviews.count()

        return context


class ProfileDetailView(LoginRequiredMixin, DetailView):
    """Профил на потребител (вижда се само от влезли потребители)."""

    model = AppUser
    template_name = 'accounts/profile_detail.html'
    context_object_name = 'profile'


class ProfileEditView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    """Редактиране на собствения профил."""

    form_class = ProfileEditForm
    template_name = 'accounts/profile_edit.html'
    success_message = 'Your profile was updated.'

    def get_object(self, queryset=None):
        # Винаги се редактира текущият потребител – няма id в адреса,
        # така че никой не може да редактира чужд профил.
        return self.request.user

    def get_success_url(self):
        return self.request.user.get_absolute_url()


class ProfileDeleteView(LoginRequiredMixin, DeleteView):
    """Изтриване на собствения профил (с потвърждение)."""

    template_name = 'accounts/profile_delete.html'
    success_url = reverse_lazy('home')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        user = self.get_object()

        logout(self.request)
        user.delete()
        messages.success(self.request, 'Your account was deleted.')

        return redirect(self.success_url)
