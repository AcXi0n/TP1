from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.functions import Lower


class Recipe(models.Model):
    recipe_title = models.CharField(max_length=255)
    url = models.URLField(max_length=500, blank=True)
    record_health = models.CharField(max_length=50, blank=True)
    vote_count = models.PositiveIntegerField(default=0)
    rating = models.FloatField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(5)]
    )
    description = models.TextField(blank=True)
    cuisine = models.CharField(max_length=100, blank=True)
    course = models.CharField(max_length=100, blank=True)
    diet = models.CharField(max_length=100, blank=True)
    prep_time = models.PositiveIntegerField(null=True, blank=True, help_text="En minutes")
    cook_time = models.PositiveIntegerField(null=True, blank=True, help_text="En minutes")
    ingredients = models.TextField()
    instructions = models.TextField()
    author = models.CharField(max_length=150)
    tags = models.TextField(blank=True)
    category = models.CharField(max_length=100)

    class Meta:
        ordering = ["id"]
        # Le nom identifie la recette : il est unique, sans tenir compte de la casse.
        constraints = [
            models.UniqueConstraint(Lower("recipe_title"), name="unique_recipe_title")
        ]

    def __str__(self):
        return self.recipe_title
