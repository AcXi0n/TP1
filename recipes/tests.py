import csv
import io
import json

from django.test import TestCase

from .models import Recipe


class RecipeApiTests(TestCase):
    def create_recipe(self, title, **kwargs):
        return Recipe.objects.create(
            recipe_title=title,
            ingredients="flour",
            instructions="mix",
            author=kwargs.pop("author", "Alice"),
            category=kwargs.pop("category", "Dessert"),
            **kwargs,
        )

    def test_list_lookup_author_category_and_sorting(self):
        self.create_recipe("Slow", rating=2, prep_time=30)
        self.create_recipe("Fast", rating=5, prep_time=10)

        self.assertEqual(len(self.client.get("/api/recipes/").json()), 2)
        self.assertEqual(
            self.client.get("/api/recipes/byName/slow/").json()["recipe_title"],
            "Slow",
        )
        self.assertEqual(
            len(self.client.get("/api/recipes/byAuthor/alice/").json()), 2
        )
        self.assertEqual(
            len(self.client.get("/api/recipes/byCategory/dessert/").json()), 2
        )
        self.assertEqual(
            self.client.get("/api/recipes/orderByRating/").json()[0]["recipe_title"],
            "Fast",
        )
        self.assertEqual(
            self.client.get("/api/recipes/orderByPreptime/").json()[0]["recipe_title"],
            "Fast",
        )

    def test_create_update_vote_and_delete(self):
        payload = {
            "recipe_title": "Soup",
            "ingredients": "water",
            "instructions": "boil",
            "author": "Bob",
            "category": "Main",
        }
        created = self.client.post(
            "/api/recipes/new/",
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(created.status_code, 201)
        self.assertTrue(Recipe.objects.filter(recipe_title="Soup").exists())

        updated = self.client.patch(
            "/api/recipes/Soup/update/",
            data=json.dumps({"description": "Warm and filling"}),
            content_type="application/json",
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["description"], "Warm and filling")

        voted = self.client.post(
            "/api/recipes/Soup/vote/",
            data=json.dumps({"rating": 4}),
            content_type="application/json",
        )
        self.assertEqual(voted.json()["vote_count"], 1)
        self.assertEqual(voted.json()["rating"], 4)

        unscored_vote = self.client.post(
            "/api/recipes/Soup/vote/",
            data=json.dumps({}),
            content_type="application/json",
        )
        self.assertEqual(unscored_vote.json()["vote_count"], 2)

        deleted = self.client.delete("/api/recipes/Soup/delete/")
        self.assertEqual(deleted.status_code, 200)
        self.assertFalse(Recipe.objects.filter(recipe_title="Soup").exists())

    def test_export_streams_csv_with_header_and_recipe(self):
        self.create_recipe("Crème brûlée")

        response = self.client.get("/api/recipes/export/csv/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv; charset=utf-8")
        rows = list(csv.reader(io.StringIO(b"".join(response.streaming_content).decode())))
        self.assertEqual(rows[0][0], "recipe_title")
        self.assertEqual(rows[1][0], "Crème brûlée")

    def test_invalid_json_and_missing_recipe_return_client_errors(self):
        response = self.client.post(
            "/api/recipes/new/", data="{", content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.get("/api/recipes/byName/missing/").status_code, 404)
