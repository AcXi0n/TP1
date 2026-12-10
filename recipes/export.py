import csv
from io import StringIO

from .models import Recipe

FIELDS = [
    'recipe_title', 'url', 'record_health', 'vote_count', 'rating', 'description',
    'cuisine', 'course', 'diet', 'prep_time', 'cook_time', 'ingredients',
    'instructions', 'author', 'tags', 'category',
]


def recipe_csv_rows(recipes):
    """Yield the CSV header and rows without materializing the full queryset."""
    yield _csv_line(FIELDS)
    for recipe in recipes:
        yield _csv_line([getattr(recipe, field) for field in FIELDS])


def _csv_line(values):
    buffer = StringIO(newline="")
    csv.writer(buffer).writerow(values)
    return buffer.getvalue()
