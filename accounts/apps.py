from django.apps import AppConfig
from django.db.models.signals import post_migrate


class AccountsConfig(AppConfig):
    name = 'accounts'

    def ready(self):
        from accounts.groups import create_default_groups

        # След миграциите се създават групите „Moderators“ и „Content Editors“
        post_migrate.connect(create_default_groups)
