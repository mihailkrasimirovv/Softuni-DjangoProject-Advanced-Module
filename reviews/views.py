from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from reviews.forms import ReviewForm
from reviews.models import Review
from trails.models import Trail


class MyReviewListView(LoginRequiredMixin, ListView):
    """Всички ревюта на текущия потребител."""

    template_name = 'reviews/my_reviews.html'
    context_object_name = 'reviews'
    paginate_by = 10

    def get_queryset(self):
        return Review.objects.filter(author=self.request.user)


class ReviewCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Писане на ревю за маршрута, чийто номер е в адреса."""

    model = Review
    form_class = ReviewForm
    template_name = 'reviews/review_form.html'
    success_message = 'Thank you for your review.'

    def get_trail(self):
        return get_object_or_404(Trail, pk=self.kwargs['trail_pk'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['trail'] = self.get_trail()
        return context

    def form_valid(self, form):
        trail = self.get_trail()

        # Позволено е само едно ревю на потребител за маршрут
        if Review.objects.filter(trail=trail, author=self.request.user).exists():
            form.add_error(None, 'You have already reviewed this trail. You can edit your review.')
            return self.form_invalid(form)

        form.instance.trail = trail
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.trail.get_absolute_url()


class ReviewUpdateView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, UpdateView):
    """Редактиране на ревю – само от автора или модератор."""

    model = Review
    form_class = ReviewForm
    template_name = 'reviews/review_form.html'
    success_message = 'The review was updated.'

    def test_func(self):
        # Ако върне False, потребителят вижда страница 403
        review = self.get_object()
        user = self.request.user
        return review.author == user or user.has_perm('reviews.change_review')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['trail'] = self.object.trail
        return context

    def get_success_url(self):
        return self.object.trail.get_absolute_url()


class ReviewDeleteView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, DeleteView):
    """Изтриване на ревю (с потвърждение)."""

    model = Review
    template_name = 'reviews/review_delete.html'
    context_object_name = 'review'
    success_message = 'The review was deleted.'

    def test_func(self):
        review = self.get_object()
        user = self.request.user
        return review.author == user or user.has_perm('reviews.delete_review')

    def get_success_url(self):
        return self.object.trail.get_absolute_url()
