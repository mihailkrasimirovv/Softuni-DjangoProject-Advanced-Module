"""
Миграция с начални данни: няколко региона и етикета,
за да може веднага да се добавят маршрути.
"""

from django.db import migrations

REGIONS = ['Vitosha', 'Rila', 'Pirin', 'Rhodopes', 'Balkan Mountains', 'Strandzha']
TAGS = ['waterfall', 'lake', 'summit', 'family friendly', 'forest', 'panorama', 'hut']


def add_regions_and_tags(apps, schema_editor):
    Region = apps.get_model('trails', 'Region')
    Tag = apps.get_model('trails', 'Tag')

    for name in REGIONS:
        Region.objects.get_or_create(name=name)
    for name in TAGS:
        Tag.objects.get_or_create(name=name)


def remove_regions_and_tags(apps, schema_editor):
    Region = apps.get_model('trails', 'Region')
    Tag = apps.get_model('trails', 'Tag')

    Tag.objects.filter(name__in=TAGS).delete()
    # Трият се само регионите без маршрути (връзката е защитена с PROTECT)
    Region.objects.filter(name__in=REGIONS, trails__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('trails', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(add_regions_and_tags, remove_regions_and_tags),
    ]
