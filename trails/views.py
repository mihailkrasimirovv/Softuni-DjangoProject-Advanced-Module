from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Avg, Count, F
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView,
)

from trails.forms import TrailFilterForm, TrailForm
from trails.models import Region, Tag, Trail


class TrailListView(ListView):
    """Всички маршрути – с търсене, филтри, подреждане и страници."""

    model = Trail
    template_name = 'trails/trail_list.html'
    context_object_name = 'trails'
    paginate_by = 6

    def get_queryset(self):
        # avg_rating е средната оценка от ревютата – трябва ни за подреждането
        trails = Trail.objects.annotate(avg_rating=Avg('reviews__rating'))

        form = TrailFilterForm(self.request.GET)

        # Ако във филтрите има невалидна стойност, се показват всички маршрути
        if not form.is_valid():
            return trails.order_by('-created_at')

        search = form.cleaned_data['search']
        region = form.cleaned_data['region']
        difficulty = form.cleaned_data['difficulty']
        tag = form.cleaned_data['tag']
        sort = form.cleaned_data['sort']

        # Филтриране
        if search:
            trails = trails.filter(name__icontains=search)
        if region:
            trails = trails.filter(region=region)
        if difficulty:
            trails = trails.filter(difficulty=difficulty)
        if tag:
            trails = trails.filter(tags=tag)

        # Подреждане
        if sort == 'name':
            trails = trails.order_by('name')
        elif sort == 'shortest':
            trails = trails.order_by('length_km')
        elif sort == 'longest':
            trails = trails.order_by('-length_km')
        elif sort == 'rating':
            # най-високата оценка първа, маршрутите без оценка – накрая
            trails = trails.order_by(F('avg_rating').desc(nulls_last=True), 'name')
        else:
            trails = trails.order_by('-created_at')

        return trails

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = TrailFilterForm(self.request.GET)
        return context


class ExploreView(TemplateView):
    """Преглед по региони и етикети, с брой маршрути за всеки."""

    template_name = 'trails/explore.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['regions'] = Region.objects.annotate(trail_count=Count('trails'))
        context['tags'] = Tag.objects.annotate(trail_count=Count('trails'))
        return context


class TrailDetailView(DetailView):
    """Страница на един маршрут – с ревютата и предстоящите преходи."""

    model = Trail
    template_name = 'trails/trail_detail.html'
    context_object_name = 'trail'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        trail = self.object
        user = self.request.user

        context['reviews'] = trail.reviews.all()
        context['upcoming_hikes'] = trail.hikes.filter(start_time__gte=timezone.now())

        # Кои бутони да се покажат в шаблона
        context['can_edit'] = user == trail.owner or user.has_perm('trails.change_trail')
        context['can_delete'] = user == trail.owner or user.has_perm('trails.delete_trail')

        if user.is_authenticated:
            context['already_reviewed'] = trail.reviews.filter(author=user).exists()
        else:
            context['already_reviewed'] = False

        return context


class TrailCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Добавяне на маршрут. Собственик става текущият потребител."""

    model = Trail
    form_class = TrailForm
    template_name = 'trails/trail_form.html'
    success_message = 'The trail was added.'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class TrailUpdateView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, UpdateView):
    """Редактиране на маршрут – само от собственика или модератор."""

    model = Trail
    form_class = TrailForm
    template_name = 'trails/trail_form.html'
    success_message = 'The trail was updated.'

    def test_func(self):
        # Ако върне False, потребителят вижда страница 403
        trail = self.get_object()
        user = self.request.user
        return trail.owner == user or user.has_perm('trails.change_trail')


class TrailDeleteView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, DeleteView):
    """Изтриване на маршрут (с потвърждение)."""

    model = Trail
    template_name = 'trails/trail_delete.html'
    context_object_name = 'trail'
    success_url = reverse_lazy('trail-list')
    success_message = 'The trail was deleted.'

    def test_func(self):
        trail = self.get_object()
        user = self.request.user
        return trail.owner == user or user.has_perm('trails.delete_trail')
