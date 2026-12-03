from django.contrib import admin

from trails.models import Region, Tag, Trail


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Trail)
class TrailAdmin(admin.ModelAdmin):
    list_display = ('name', 'region', 'difficulty', 'length_km', 'owner', 'created_at')
    list_filter = ('difficulty', 'region', 'tags')
    search_fields = ('name', 'description')
    filter_horizontal = ('tags',)
