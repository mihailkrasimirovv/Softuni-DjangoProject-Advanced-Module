from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from hikes.forms import HikeEditForm, HikeForm
from hikes.models import Hike
from hikes.tasks import notify_organizer


class HikeListView(ListView):
    """Списък с преходи: предстоящи (по подразбиране) или минали (?show=past)."""

    model = Hike
    template_name = 'hikes/hike_list.html'
    context_object_name = 'hikes'
    paginate_by = 6

    def get_queryset(self):
        now = timezone.now()

        if self.request.GET.get('show') == 'past':
            # минали преходи – най-скорошният първи
            return Hike.objects.filter(start_time__lt=now).order_by('-start_time')

        # предстоящи преходи – най-близкият първи
        return Hike.objects.filter(start_time__gte=now).order_by('start_time')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['showing_past'] = self.request.GET.get('show') == 'past'
        return context


class HikeDetailView(DetailView):
    """Страница на един преход – с участниците и бутони за записване."""

    model = Hike
    template_name = 'hikes/hike_detail.html'
    context_object_name = 'hike'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        hike = self.object
        user = self.request.user

        context['participants'] = hike.participants.all()

        if user.is_authenticated:
            context['has_joined'] = hike.participants.filter(pk=user.pk).exists()
        else:
            context['has_joined'] = False

        # Кои бутони да се покажат в шаблона
        context['can_edit'] = user == hike.organizer or user.has_perm('hikes.change_hike')
        context['can_delete'] = user == hike.organizer or user.has_perm('hikes.delete_hike')

        return context


class HikeCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Планиране на преход. Организаторът автоматично става участник."""

    model = Hike
    form_class = HikeForm
    template_name = 'hikes/hike_form.html'
    success_message = 'The hike was created. You are the first participant.'

    def get_initial(self):
        # При идване от страницата на маршрут (?trail=5) той е избран предварително
        initial = super().get_initial()
        initial['trail'] = self.request.GET.get('trail')
        return initial

    def form_valid(self, form):
        form.instance.organizer = self.request.user
        response = super().form_valid(form)
        self.object.participants.add(self.request.user)
        return response


class HikeUpdateView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, UpdateView):
    """Редактиране на преход – само от организатора или модератор."""

    model = Hike
    form_class = HikeEditForm
    template_name = 'hikes/hike_form.html'
    success_message = 'The hike was updated.'

    def test_func(self):
        # Ако върне False, потребителят вижда страница 403
        hike = self.get_object()
        user = self.request.user
        return hike.organizer == user or user.has_perm('hikes.change_hike')


class HikeDeleteView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, DeleteView):
    """Изтриване на преход (с потвърждение)."""

    model = Hike
    template_name = 'hikes/hike_delete.html'
    context_object_name = 'hike'
    success_url = reverse_lazy('hike-list')
    success_message = 'The hike was deleted.'

    def test_func(self):
        hike = self.get_object()
        user = self.request.user
        return hike.organizer == user or user.has_perm('hikes.delete_hike')


class HikeJoinView(LoginRequiredMixin, View):
    """Записване за преход (само с POST заявка)."""

    def post(self, request, pk):
        hike = get_object_or_404(Hike, pk=pk)

        if hike.is_past:
            messages.error(request, 'This hike has already taken place.')
        elif hike.participants.filter(pk=request.user.pk).exists():
            messages.info(request, 'You have already joined this hike.')
        elif hike.is_full:
            messages.error(request, 'Sorry, this hike is full.')
        else:
            hike.participants.add(request.user)
            notify_organizer.delay(hike.pk, request.user.pk)  # асинхронна задача
            messages.success(request, 'You joined the hike.')

        return redirect(hike)


class HikeLeaveView(LoginRequiredMixin, View):
    """Отписване от преход (само с POST заявка)."""

    def post(self, request, pk):
        hike = get_object_or_404(Hike, pk=pk)

        if request.user == hike.organizer:
            messages.error(request, 'The organizer cannot leave the hike. Delete it instead.')
        else:
            hike.participants.remove(request.user)
            messages.success(request, 'You left the hike.')

        return redirect(hike)
