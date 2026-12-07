from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from common.templatetags.trail_tags import difficulty_color, stars
from common.validators import validate_capitalized


class TemplateFilterTests(SimpleTestCase):
    def test_stars_filter(self):
        self.assertEqual(stars(3), '★★★☆☆')
        self.assertEqual(stars(4.6), '★★★★★')
        self.assertEqual(stars(None), '')

    def test_difficulty_color_filter(self):
        self.assertEqual(difficulty_color('hard'), 'danger')
        self.assertEqual(difficulty_color('unknown'), 'secondary')


class ValidatorTests(SimpleTestCase):
    def test_validate_capitalized(self):
        validate_capitalized('Rila')  # не трябва да хвърля грешка

        with self.assertRaises(ValidationError):
            validate_capitalized('rila')


class PublicPageTests(TestCase):
    def test_home_and_about_are_public(self):
        self.assertEqual(self.client.get(reverse('home')).status_code, 200)
        self.assertEqual(self.client.get(reverse('about')).status_code, 200)

    def test_navigation_hides_private_links_from_anonymous_users(self):
        response = self.client.get(reverse('home'))

        self.assertContains(response, reverse('login'))
        self.assertNotContains(response, reverse('dashboard'))

    def test_unknown_address_returns_custom_404_page(self):
        response = self.client.get('/no-such-page/')

        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')
