from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from reviews.models import Review
from trails.models import Region, Trail

User = get_user_model()

PASSWORD = 'Str0ng-Pass-123'


class ReviewTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user('author', 'author@example.com', PASSWORD)
        self.other = User.objects.create_user('other', 'other@example.com', PASSWORD)
        self.trail = Trail.objects.create(
            name='Golden Bridges',
            description='A pleasant walk through an old beech forest.',
            length_km=8,
            region=Region.objects.get(name='Vitosha'),
            owner=self.other,
        )
        self.create_url = reverse('review-create', kwargs={'trail_pk': self.trail.pk})

    def test_create_review_sets_author_and_trail(self):
        self.client.login(username='author', password=PASSWORD)

        response = self.client.post(self.create_url, {'rating': 4, 'text': 'Lovely and easy walk.'})

        review = Review.objects.get()
        self.assertEqual(review.author, self.author)
        self.assertEqual(review.trail, self.trail)
        self.assertRedirects(response, self.trail.get_absolute_url())

    def test_second_review_for_same_trail_is_rejected(self):
        Review.objects.create(trail=self.trail, author=self.author, rating=5, text='Great trail, loved it.')
        self.client.login(username='author', password=PASSWORD)

        response = self.client.post(self.create_url, {'rating': 1, 'text': 'Changed my mind about it.'})

        self.assertContains(response, 'You have already reviewed this trail.')
        self.assertEqual(Review.objects.count(), 1)

    def test_rating_above_five_is_rejected(self):
        self.client.login(username='author', password=PASSWORD)

        self.client.post(self.create_url, {'rating': 9, 'text': 'Better than perfect!'})

        self.assertEqual(Review.objects.count(), 0)

    def test_average_rating_of_trail(self):
        Review.objects.create(trail=self.trail, author=self.author, rating=5, text='Great trail, loved it.')
        Review.objects.create(trail=self.trail, author=self.other, rating=2, text='Too crowded for me.')

        self.assertEqual(self.trail.average_rating(), 3.5)

    def test_other_user_cannot_edit_review(self):
        review = Review.objects.create(
            trail=self.trail, author=self.author, rating=5, text='Great trail, loved it.',
        )
        self.client.login(username='other', password=PASSWORD)

        response = self.client.get(reverse('review-update', kwargs={'pk': review.pk}))

        self.assertEqual(response.status_code, 403)

    def test_my_reviews_shows_only_own_reviews(self):
        Review.objects.create(trail=self.trail, author=self.author, rating=5, text='Great trail, loved it.')
        Review.objects.create(trail=self.trail, author=self.other, rating=2, text='Too crowded for me.')
        self.client.login(username='author', password=PASSWORD)

        response = self.client.get(reverse('my-reviews'))

        self.assertEqual(len(response.context['reviews']), 1)
