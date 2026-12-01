from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from accounts.models import AppUser


@admin.register(AppUser)
class AppUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'city', 'is_staff')
    search_fields = ('username', 'email', 'city')

    # Добавя допълнителните полета към стандартната форма в админ панела
    fieldsets = UserAdmin.fieldsets + (
        ('Profile', {'fields': ('city', 'bio', 'avatar')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Profile', {'fields': ('email', 'city')}),
    )
