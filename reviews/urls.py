from django.urls import path

from reviews import views

urlpatterns = [
    path('mine/', views.MyReviewListView.as_view(), name='my-reviews'),
    path('add/<int:trail_pk>/', views.ReviewCreateView.as_view(), name='review-create'),
    path('<int:pk>/edit/', views.ReviewUpdateView.as_view(), name='review-update'),
    path('<int:pk>/delete/', views.ReviewDeleteView.as_view(), name='review-delete'),
]
