from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from hikes.forms import HikeEditForm, HikeForm
from hikes.models import Hike
from hikes.tasks import send_hike_reminders
from trails.models import Region, Trail

User = get_user_model()

PASSWORD = 'Str0ng-Pass-123'


class HikeTestCase(TestCase):
    """Общи данни за тестовете на преходите."""

    def setUp(self):
        self.organizer = User.objects.create_user('organizer', 'organizer@example.com', PASSWORD)
        self.guest = User.objects.create_user('guest', 'guest@example.com', PASSWORD)

        self.trail = Trail.objects.create(
            name='Golden Bridges',
            description='A pleasant walk through an old beech forest.',
            length_km=8,
            region=Region.objects.get(name='Vitosha'),
            owner=self.organizer,
        )
        self.hike = Hike.objects.create(
            title='Sunday morning walk',
            trail=self.trail,
            organizer=self.organizer,
            start_time=timezone.now() + timedelta(hours=12),
            meeting_point='Parking lot',
            max_participants=2,
        )
        self.hike.participants.add(self.organizer)

    def get_form_data(self, **changes):
        data = {
            'title': 'Evening walk to the hut',
            'trail': self.trail.pk,
            'start_time': (timezone.now() + timedelta(days=3)).strftime('%Y-%m-%dT%H:%M'),
            'meeting_point': 'Bus stop',
            'max_participants': 8,
            'notes': '',
        }
        data.update(changes)
        return data


class HikeModelAndFormTests(HikeTestCase):
    def test_free_spots_and_is_full(self):
        self.assertEqual(self.hike.free_spots, 1)
        self.assertFalse(self.hike.is_full)

        self.hike.participants.add(self.guest)

        self.assertEqual(self.hike.free_spots, 0)
        self.assertTrue(self.hike.is_full)

    def test_form_rejects_date_in_the_past(self):
        yesterday = (timezone.now() - timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')
        form = HikeForm(self.get_form_data(start_time=yesterday))

        self.assertFalse(form.is_valid())
        self.assertIn('start_time', form.errors)

    def test_edit_form_rejects_limit_below_joined_count(self):
        self.hike.max_participants = 5
        self.hike.save()
        self.hike.participants.add(self.guest)
        third = User.objects.create_user('third', 'third@example.com', PASSWORD)
        self.hike.participants.add(third)

        form = HikeEditForm(self.get_form_data(max_participants=2), instance=self.hike)

        self.assertFalse(form.is_valid())
        self.assertIn('max_participants', form.errors)


class HikeViewTests(HikeTestCase):
    def test_create_makes_organizer_first_participant(self):
        self.client.login(username='guest', password=PASSWORD)

        self.client.post(reverse('hike-create'), self.get_form_data())

        hike = Hike.objects.get(title='Evening walk to the hut')
        self.assertEqual(hike.organizer, self.guest)
        self.assertIn(self.guest, hike.participants.all())

    def test_join_adds_participant_and_notifies_organizer(self):
        self.client.login(username='guest', password=PASSWORD)

        self.client.post(reverse('hike-join', kwargs={'pk': self.hike.pk}))

        self.assertIn(self.guest, self.hike.participants.all())
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['organizer@example.com'])

    def test_cannot_join_full_hike(self):
        self.hike.participants.add(self.guest)
        late = User.objects.create_user('late', 'late@example.com', PASSWORD)
        self.client.login(username='late', password=PASSWORD)

        self.client.post(reverse('hike-join', kwargs={'pk': self.hike.pk}))

        self.assertNotIn(late, self.hike.participants.all())

    def test_leave_removes_participant(self):
        self.hike.participants.add(self.guest)
        self.client.login(username='guest', password=PASSWORD)

        self.client.post(reverse('hike-leave', kwargs={'pk': self.hike.pk}))

        self.assertNotIn(self.guest, self.hike.participants.all())

    def test_join_does_not_work_with_get_request(self):
        self.client.login(username='guest', password=PASSWORD)

        response = self.client.get(reverse('hike-join', kwargs={'pk': self.hike.pk}))

        self.assertEqual(response.status_code, 405)

    def test_only_organizer_can_delete(self):
        self.client.login(username='guest', password=PASSWORD)

        response = self.client.post(reverse('hike-delete', kwargs={'pk': self.hike.pk}))

        self.assertEqual(response.status_code, 403)
        self.assertTrue(Hike.objects.filter(pk=self.hike.pk).exists())


class HikeTaskTests(HikeTestCase):
    def test_reminder_task_emails_participants_of_tomorrows_hikes(self):
        result = send_hike_reminders()

        self.assertEqual(result, 'Reminders sent for 1 hike(s)')
        self.assertEqual(mail.outbox[0].to, ['organizer@example.com'])
