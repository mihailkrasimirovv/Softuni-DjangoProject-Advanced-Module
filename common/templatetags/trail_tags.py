"""Собствени филтри и тагове за шаблоните. Зареждат се с {% load trail_tags %}."""

from datetime import date

from django import template

register = template.Library()


@register.filter
def stars(rating):
    """Превръща оценка (1–5) в звездички: 3 -> ★★★☆☆"""
    if rating is None:
        return ''

    full_stars = round(rating)
    empty_stars = 5 - full_stars

    return '★' * full_stars + '☆' * empty_stars


@register.filter
def difficulty_color(difficulty):
    """Връща Bootstrap цвят според трудността на маршрута."""
    if difficulty == 'easy':
        return 'success'    # зелено
    elif difficulty == 'moderate':
        return 'warning'    # жълто
    elif difficulty == 'hard':
        return 'danger'     # червено
    else:
        return 'secondary'  # сиво


@register.simple_tag
def copyright_years(start_year):
    """Връща '2025' или '2025–2026' за долния колонтитул."""
    current_year = date.today().year

    if current_year > start_year:
        return f'{start_year}–{current_year}'
    return str(start_year)
