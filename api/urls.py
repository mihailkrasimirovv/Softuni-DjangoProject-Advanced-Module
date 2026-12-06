from django.urls import path

from api import views

urlpatterns = [
    path('trails/', views.TrailListCreateAPIView.as_view(), name='api-trail-list'),
    path('trails/<int:pk>/', views.TrailDetailAPIView.as_view(), name='api-trail-detail'),
    path('hikes/', views.UpcomingHikeListAPIView.as_view(), name='api-hike-list'),
]
