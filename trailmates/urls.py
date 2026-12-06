"""Главни URL адреси на проекта."""

from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('common.urls')),
    path('accounts/', include('accounts.urls')),
    path('trails/', include('trails.urls')),
    path('hikes/', include('hikes.urls')),
    path('reviews/', include('reviews.urls')),
    path('api/', include('api.urls')),

    # Качените файлове (снимки) се сервират от папката media
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]
