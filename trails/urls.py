from django.urls import path

from trails import views

urlpatterns = [
    path('', views.TrailListView.as_view(), name='trail-list'),
    path('explore/', views.ExploreView.as_view(), name='explore'),
    path('add/', views.TrailCreateView.as_view(), name='trail-create'),
    path('<int:pk>/', views.TrailDetailView.as_view(), name='trail-detail'),
    path('<int:pk>/edit/', views.TrailUpdateView.as_view(), name='trail-update'),
    path('<int:pk>/delete/', views.TrailDeleteView.as_view(), name='trail-delete'),
]
