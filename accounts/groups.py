"""
Създава двете потребителски групи и техните права.

Функцията се извиква автоматично след всяко `python manage.py migrate`
(виж accounts/apps.py), така че групите винаги съществуват в админ панела.
"""

from django.contrib.auth.models import Group, Permission

# име на групата -> списък с права (codename)
GROUP_PERMISSIONS = {
    # Модераторите могат да редактират и трият чуждо съдържание
    'Moderators': [
        'change_trail', 'delete_trail',
        'change_hike', 'delete_hike',
        'change_review', 'delete_review',
    ],
    # Редакторите поддържат регионите и етикетите
    'Content Editors': [
        'add_region', 'change_region', 'delete_region',
        'add_tag', 'change_tag', 'delete_tag',
    ],
}


def create_default_groups(**kwargs):
    for group_name, codenames in GROUP_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=group_name)
        permissions = Permission.objects.filter(codename__in=codenames)
        group.permissions.add(*permissions)
