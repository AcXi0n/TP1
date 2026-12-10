from django.contrib import admin

from .models import Recipe


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ['recipe_title', 'author', 'category', 'rating', 'vote_count', 'prep_time']
    search_fields = ['recipe_title', 'author', 'category']
