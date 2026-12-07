from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core import mail
from django.test import TestCase
from django.urls import reverse

User = get_user_model()

PASSWORD = 'Str0ng-Pass-123'


class RegistrationTests(TestCase):
    def get_valid_data(self):
        return {
            'username': 'newhiker',
            'email': 'newhiker@example.com',
            'city': 'Sofia',
            'password1': PASSWORD,
            'password2': PASSWORD,
        }

    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(reverse('register'), self.get_valid_data())

        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(User.objects.filter(username='newhiker').exists())
        # След регистрация потребителят е влязъл
        self.assertIn('_auth_user_id', self.client.session)

    def test_register_sends_welcome_email(self):
        self.client.post(reverse('register'), self.get_valid_data())

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['newhiker@example.com'])

    def test_register_with_existing_email_shows_error(self):
        User.objects.create_user('first', 'newhiker@example.com', PASSWORD)

        response = self.client.post(reverse('register'), self.get_valid_data())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'A user with this email already exists.')
        self.assertFalse(User.objects.filter(username='newhiker').exists())

    def test_register_with_different_passwords_fails(self):
        data = self.get_valid_data()
        data['password2'] = 'Something-Else-456'

        response = self.client.post(reverse('register'), data)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newhiker').exists())


class LoginLogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('hiker', 'hiker@example.com', PASSWORD)

    def test_login_with_wrong_password_shows_custom_message(self):
        response = self.client.post(reverse('login'), {'username': 'hiker', 'password': 'wrong'})

        self.assertContains(response, 'Wrong username or password.')

    def test_logout_logs_the_user_out(self):
        self.client.login(username='hiker', password=PASSWORD)

        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)


class ProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('hiker', 'hiker@example.com', PASSWORD)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_profile_edit_saves_changes_but_not_username(self):
        self.client.login(username='hiker', password=PASSWORD)

        self.client.post(reverse('profile-edit'), {
            'username': 'hacker',  # полето е изключено и трябва да се игнорира
            'email': 'hiker@example.com',
            'first_name': 'Ivan',
            'last_name': 'Petrov',
            'city': 'Plovdiv',
            'bio': '',
        })

        self.user.refresh_from_db()
        self.assertEqual(self.user.username, 'hiker')
        self.assertEqual(self.user.city, 'Plovdiv')
        self.assertEqual(self.user.display_name, 'Ivan Petrov')

    def test_profile_delete_asks_for_confirmation_then_deletes(self):
        self.client.login(username='hiker', password=PASSWORD)

        # GET показва само страница за потвърждение
        response = self.client.get(reverse('profile-delete'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username='hiker').exists())

        # POST изтрива профила
        self.client.post(reverse('profile-delete'))
        self.assertFalse(User.objects.filter(username='hiker').exists())


class GroupTests(TestCase):
    def test_default_groups_exist_with_different_permissions(self):
        moderators = Group.objects.get(name='Moderators')
        editors = Group.objects.get(name='Content Editors')

        moderator_permissions = set(moderators.permissions.values_list('codename', flat=True))
        editor_permissions = set(editors.permissions.values_list('codename', flat=True))

        self.assertIn('delete_review', moderator_permissions)
        self.assertIn('add_tag', editor_permissions)
        self.assertFalse(moderator_permissions & editor_permissions)
