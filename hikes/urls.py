from django.urls import path

from hikes import views

urlpatterns = [
    path('', views.HikeListView.as_view(), name='hike-list'),
    path('add/', views.HikeCreateView.as_view(), name='hike-create'),
    path('<int:pk>/', views.HikeDetailView.as_view(), name='hike-detail'),
    path('<int:pk>/edit/', views.HikeUpdateView.as_view(), name='hike-update'),
    path('<int:pk>/delete/', views.HikeDeleteView.as_view(), name='hike-delete'),
    path('<int:pk>/join/', views.HikeJoinView.as_view(), name='hike-join'),
    path('<int:pk>/leave/', views.HikeLeaveView.as_view(), name='hike-leave'),
]
