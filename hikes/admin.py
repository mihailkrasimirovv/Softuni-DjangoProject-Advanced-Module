from django.contrib import admin

from hikes.models import Hike


@admin.register(Hike)
class HikeAdmin(admin.ModelAdmin):
    list_display = ('title', 'trail', 'organizer', 'start_time', 'max_participants')
    list_filter = ('start_time', 'trail__region')
    search_fields = ('title', 'meeting_point')
    filter_horizontal = ('participants',)
