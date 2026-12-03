from django.contrib.auth import get_user_model
from django.views.generic import TemplateView

from trails.models import Trail


class HomeView(TemplateView):
    """Начална страница – последни маршрути, предстоящи преходи и статистика."""

    template_name = 'common/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # данни за началната страница
        context['latest_trails'] = Trail.objects.all()[:3]
        context['trail_count'] = Trail.objects.count()
        context['user_count'] = get_user_model().objects.count()

        return context


class AboutView(TemplateView):
    """Статична страница „За проекта“."""

    template_name = 'common/about.html'
