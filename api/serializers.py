from rest_framework import serializers

from hikes.models import Hike
from trails.models import Region, Tag, Trail


class TrailSerializer(serializers.ModelSerializer):
    """Маршрут във вид на JSON. Регионът и етикетите се подават по име."""

    owner = serializers.StringRelatedField(read_only=True)
    region = serializers.SlugRelatedField(slug_field='name', queryset=Region.objects.all())
    tags = serializers.SlugRelatedField(
        slug_field='name',
        queryset=Tag.objects.all(),
        many=True,
        required=False,
    )
    average_rating = serializers.FloatField(read_only=True)

    class Meta:
        model = Trail
        fields = (
            'id', 'name', 'description', 'length_km', 'elevation_gain_m',
            'difficulty', 'region', 'tags', 'owner', 'average_rating', 'created_at',
        )


class HikeSerializer(serializers.ModelSerializer):
    """Преход във вид на JSON (само за четене)."""

    trail = serializers.StringRelatedField()
    organizer = serializers.StringRelatedField()
    free_spots = serializers.IntegerField(read_only=True)

    class Meta:
        model = Hike
        fields = (
            'id', 'title', 'trail', 'organizer', 'start_time',
            'meeting_point', 'max_participants', 'free_spots',
        )
