from django.utils import timezone
from rest_framework import generics, permissions

from api.permissions import IsOwnerOrReadOnly
from api.serializers import HikeSerializer, TrailSerializer
from hikes.models import Hike
from trails.models import Trail


class TrailListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/trails/ – списък с маршрути (за всички)
    POST /api/trails/ – добавяне на маршрут (само за влезли потребители)
    """

    queryset = Trail.objects.all()
    serializer_class = TrailSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TrailDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET              /api/trails/<id>/ – един маршрут (за всички)
    PUT/PATCH/DELETE /api/trails/<id>/ – само за собственика
    """

    queryset = Trail.objects.all()
    serializer_class = TrailSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]


class UpcomingHikeListAPIView(generics.ListAPIView):
    """GET /api/hikes/ – предстоящите преходи (за всички, само за четене)."""

    serializer_class = HikeSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Hike.objects.filter(start_time__gte=timezone.now())
