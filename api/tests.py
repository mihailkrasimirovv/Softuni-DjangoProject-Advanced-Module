from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from trails.models import Region, Trail

User = get_user_model()

PASSWORD = 'Str0ng-Pass-123'


class TrailApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user('owner', 'owner@example.com', PASSWORD)
        self.other = User.objects.create_user('other', 'other@example.com', PASSWORD)
        self.trail = Trail.objects.create(
            name='Golden Bridges',
            description='A pleasant walk through an old beech forest.',
            length_km=8,
            region=Region.objects.get(name='Vitosha'),
            owner=self.owner,
        )
        self.list_url = reverse('api-trail-list')
        self.detail_url = reverse('api-trail-detail', kwargs={'pk': self.trail.pk})
        self.new_trail = {
            'name': 'Boyana Waterfall',
            'description': 'A steep but short climb to the waterfall.',
            'length_km': '6.5',
            'difficulty': 'moderate',
            'region': 'Vitosha',
            'tags': ['waterfall', 'forest'],
        }

    def test_anyone_can_list_trails(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['owner'], 'owner')

    def test_anonymous_user_cannot_create_trail(self):
        response = self.client.post(self.list_url, self.new_trail, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_logged_in_user_creates_trail_as_owner(self):
        self.client.force_authenticate(self.other)

        response = self.client.post(self.list_url, self.new_trail, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        trail = Trail.objects.get(name='Boyana Waterfall')
        self.assertEqual(trail.owner, self.other)
        self.assertEqual(trail.tags.count(), 2)

    def test_invalid_data_returns_errors(self):
        self.client.force_authenticate(self.other)
        self.new_trail['name'] = 'lowercase name'

        response = self.client.post(self.list_url, self.new_trail, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('name', response.data)

    def test_only_owner_can_delete_trail(self):
        self.client.force_authenticate(self.other)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.owner)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_hikes_endpoint_is_public(self):
        response = self.client.get(reverse('api-hike-list'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
