from django.contrib import admin

from reviews.models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('trail', 'author', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('text', 'trail__name', 'author__username')
