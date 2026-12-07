from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from trails.forms import TrailForm
from trails.models import Region, Trail

User = get_user_model()

PASSWORD = 'Str0ng-Pass-123'
DESCRIPTION = 'A pleasant walk through an old beech forest.'


class TrailTestCase(TestCase):
    """Общи данни за тестовете на маршрутите."""

    def setUp(self):
        self.owner = User.objects.create_user('owner', 'owner@example.com', PASSWORD)
        self.other = User.objects.create_user('other', 'other@example.com', PASSWORD)
        self.region = Region.objects.get(name='Vitosha')  # идва от миграцията с начални данни

        self.trail = Trail.objects.create(
            name='Golden Bridges',
            description=DESCRIPTION,
            length_km=8,
            difficulty=Trail.Difficulty.EASY,
            region=self.region,
            owner=self.owner,
        )

    def get_form_data(self, **changes):
        data = {
            'name': 'Boyana Waterfall',
            'region': self.region.pk,
            'difficulty': Trail.Difficulty.MODERATE,
            'length_km': '6.5',
            'elevation_gain_m': 400,
            'description': DESCRIPTION,
        }
        data.update(changes)
        return data


class TrailModelAndFormTests(TrailTestCase):
    def test_name_must_start_with_capital_letter(self):
        self.trail.name = 'golden bridges'

        with self.assertRaises(ValidationError):
            self.trail.full_clean()

    def test_average_rating_is_none_without_reviews(self):
        self.assertIsNone(self.trail.average_rating())

    def test_form_rejects_long_trail_marked_as_easy(self):
        form = TrailForm(self.get_form_data(difficulty=Trail.Difficulty.EASY, length_km='30'))

        self.assertFalse(form.is_valid())
        self.assertIn('difficulty', form.errors)

    def test_form_rejects_too_short_description(self):
        form = TrailForm(self.get_form_data(description='Too short'))

        self.assertFalse(form.is_valid())
        self.assertIn('description', form.errors)


class TrailListTests(TrailTestCase):
    def setUp(self):
        super().setUp()
        Trail.objects.create(
            name='Cherni Vrah',
            description=DESCRIPTION,
            length_km=14,
            difficulty=Trail.Difficulty.HARD,
            region=self.region,
            owner=self.owner,
        )

    def test_list_is_public_and_shows_all_trails(self):
        response = self.client.get(reverse('trail-list'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['trails']), 2)

    def test_list_filters_by_difficulty(self):
        response = self.client.get(reverse('trail-list'), {'difficulty': 'hard'})

        names = [trail.name for trail in response.context['trails']]
        self.assertEqual(names, ['Cherni Vrah'])

    def test_list_searches_by_name(self):
        response = self.client.get(reverse('trail-list'), {'search': 'golden'})

        names = [trail.name for trail in response.context['trails']]
        self.assertEqual(names, ['Golden Bridges'])

    def test_list_sorts_by_length(self):
        response = self.client.get(reverse('trail-list'), {'sort': 'longest'})

        names = [trail.name for trail in response.context['trails']]
        self.assertEqual(names, ['Cherni Vrah', 'Golden Bridges'])


class TrailCrudTests(TrailTestCase):
    def test_create_requires_login(self):
        response = self.client.get(reverse('trail-create'))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('trail-create')}")

    def test_create_sets_owner_and_redirects(self):
        self.client.login(username='other', password=PASSWORD)

        response = self.client.post(reverse('trail-create'), self.get_form_data())

        trail = Trail.objects.get(name='Boyana Waterfall')
        self.assertEqual(trail.owner, self.other)
        self.assertRedirects(response, trail.get_absolute_url())

    def test_owner_can_update(self):
        self.client.login(username='owner', password=PASSWORD)
        url = reverse('trail-update', kwargs={'pk': self.trail.pk})

        self.client.post(url, self.get_form_data(name='Golden Bridges Loop'))

        self.trail.refresh_from_db()
        self.assertEqual(self.trail.name, 'Golden Bridges Loop')

    def test_other_user_cannot_update(self):
        self.client.login(username='other', password=PASSWORD)
        url = reverse('trail-update', kwargs={'pk': self.trail.pk})

        response = self.client.post(url, self.get_form_data(name='Hacked'))

        self.assertEqual(response.status_code, 403)
        self.trail.refresh_from_db()
        self.assertEqual(self.trail.name, 'Golden Bridges')

    def test_moderator_can_update_foreign_trail(self):
        self.other.groups.add(Group.objects.get(name='Moderators'))
        self.client.login(username='other', password=PASSWORD)
        url = reverse('trail-update', kwargs={'pk': self.trail.pk})

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_delete_asks_for_confirmation_then_deletes(self):
        self.client.login(username='owner', password=PASSWORD)
        url = reverse('trail-delete', kwargs={'pk': self.trail.pk})

        response = self.client.get(url)
        self.assertContains(response, 'Delete this trail?')
        self.assertTrue(Trail.objects.filter(pk=self.trail.pk).exists())

        response = self.client.post(url)
        self.assertRedirects(response, reverse('trail-list'))
        self.assertFalse(Trail.objects.filter(pk=self.trail.pk).exists())
