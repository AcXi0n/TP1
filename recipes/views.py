import json

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import StreamingHttpResponse
from django.shortcuts import get_object_or_404
from oauth2_provider.contrib.rest_framework import TokenHasScope
from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, RetrieveUpdateAPIView, DestroyAPIView
from rest_framework.permissions import SAFE_METHODS
from rest_framework.response import Response
from rest_framework.views import APIView

from .export import recipe_csv_rows
from .models import Recipe
from .serializers import RecipeSerializer
from .paginations import StandardResultsSetPagination

class PublicReadTokenWrite(TokenHasScope):

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return super().has_permission(request, view)

class RecipeListView(ListAPIView):
    queryset = Recipe.objects.all()
    serializer_class = RecipeSerializer
    pagination_class = StandardResultsSetPagination

class RecipeByNameView(RetrieveAPIView):
    serializer_class = RecipeSerializer

    def get_object(self):
        recipe_name = self.kwargs.get('name')
        return get_object_or_404(Recipe, recipe_title__iexact=recipe_name)


class RecipeListByAuthorView(ListAPIView):
    serializer_class = RecipeSerializer

    def get_queryset(self):
        author = self.kwargs.get('author')
        return Recipe.objects.filter(author__iexact=author)


class RecipeListByCategoryView(ListAPIView):
    serializer_class = RecipeSerializer

    def get_queryset(self):
        category = self.kwargs.get('category')
        return Recipe.objects.filter(category__iexact=category)


class RecipeListByRating(ListAPIView):
    queryset = Recipe.objects.order_by("-rating", "id")
    serializer_class = RecipeSerializer

class RecipeListByPrepTime(ListAPIView):
    queryset = Recipe.objects.order_by("prep_time", "id")
    serializer_class = RecipeSerializer

class RecipeNewView(CreateAPIView):
    permission_classes = [PublicReadTokenWrite]
    required_scopes = ["write"]
    queryset = Recipe.objects.all()
    serializer_class = RecipeSerializer

    def perform_create(self, serializer):
        try:
            serializer.save()
        except IntegrityError:
            raise ValidationError({"detail": "Une recette portant ce nom existe déjà."})


class RecipeUpdateView(RetrieveUpdateAPIView):
    permission_classes = [PublicReadTokenWrite]
    required_scopes = ["write"]
    serializer_class = RecipeSerializer
    lookup_field = 'name'

    def get_object(self):
        name = self.kwargs.get('name')
        return get_object_or_404(Recipe, recipe_title__iexact=name)

    def perform_update(self, serializer):
        try:
            serializer.save()
        except IntegrityError:
            raise ValidationError({"detail": "Une recette portant ce nom existe déjà."})


class RecipeDeleteView(DestroyAPIView):
    permission_classes = [PublicReadTokenWrite]
    required_scopes = ["write"]
    queryset = Recipe.objects.all()

    def get_object(self):
        name = self.kwargs.get('name')
        return get_object_or_404(Recipe, recipe_title__iexact=name)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({"message": "Recipe successfully deleted"}, status=status.HTTP_200_OK)


class RecipeVoteView(APIView):
    permission_classes = [PublicReadTokenWrite]
    required_scopes = ["write"]
    def post(self, request, name):
        with transaction.atomic():
            recipe = get_object_or_404(
                Recipe.objects.select_for_update(), recipe_title__iexact=name
            )
            vote = request.data.get("rating")
            if vote is not None:
                try:
                    vote = float(vote)
                except (TypeError, ValueError):
                    return Response({"detail": "La note doit être un nombre entre 0 et 5."},
                                    status=status.HTTP_400_BAD_REQUEST)
                if not 0 <= vote <= 5:
                    return Response({"detail": "La note doit être un nombre entre 0 et 5."},
                                    status=status.HTTP_400_BAD_REQUEST)
                recipe.rating = (
                                        recipe.rating * recipe.vote_count + vote
                                ) / (recipe.vote_count + 1)
            recipe.vote_count += 1
            recipe.save(update_fields=["vote_count", "rating"])

        serializer = RecipeSerializer(recipe)
        return Response(serializer.data)


class RecipeListToCSVView(APIView):
    def get(self, request):
        response = StreamingHttpResponse(
            recipe_csv_rows(Recipe.objects.all().iterator()),
            content_type="text/csv; charset=utf-8",
        )
        response["Content-Disposition"] = 'attachment; filename="recipes.csv"'
        return response


# class LoginView(APIView):
#     def post(self, request):
#         username = request.data.get('username')
#         password = request.data.get('password')
#         if username == 'admin' and password == 'password':
#             return Response({'SUCCESS': True})
#         return Response({'SUCCESS': False}, status=status.HTTP_401_UNAUTHORIZED)




# def _recipe_data(recipe):
#     return {
#         field.name: getattr(recipe, field.name)
#         for field in Recipe._meta.concrete_fields
#     }
#
#
# def _recipes_response(recipes):
#     return JsonResponse([_recipe_data(recipe) for recipe in recipes], safe=False)
#
#
# def _request_data(request):
#     try:
#         data = json.loads(request.body)
#     except (json.JSONDecodeError, UnicodeDecodeError):
#         return None, JsonResponse({"error": "Le corps doit contenir un JSON valide."}, status=400)
#     if not isinstance(data, dict):
#         return None, JsonResponse({"error": "Le corps JSON doit être un objet."}, status=400)
#     return data, None
#
#
# def _save_error(error):
#     return JsonResponse({"error": error}, status=400)

# @require_GET
# def RecipeListView(request):
#     return _recipes_response(Recipe.objects.all())

# @require_GET
# def RecipeByNameView(request, name):
#     recipe = get_object_or_404(Recipe, recipe_title__iexact=name)
#     return JsonResponse(_recipe_data(recipe))

# @require_GET
# def RecipeListByAuthorView(request, author):
#     return _recipes_response(Recipe.objects.filter(author__iexact=author))
#
#
# @require_GET
# def RecipeListByCategoryView(request, category):
#     return _recipes_response(Recipe.objects.filter(category__iexact=category))
#
#
# @require_GET
# def RecipeListByRating(request):
#     return _recipes_response(Recipe.objects.order_by("-rating", "id"))
#
#
# @require_GET
# def RecipeListByPrepTime(request):
#     return _recipes_response(
#         Recipe.objects.order_by("prep_time", "id")
#     )
#
# @csrf_exempt
# @require_http_methods(["POST"])
# def RecipeNew(request):
#     print(request.body)
#     data, error = _request_data(request)
#     if error:
#         return error
#
#     recipe = Recipe(**{
#         field: value
#         for field, value in data.items()
#         if field in {model_field.name for model_field in Recipe._meta.fields}
#         and field != "id"
#     })
#     try:
#         recipe.full_clean()
#         recipe.save()
#     except ValidationError as exc:
#         return _save_error(exc.message_dict if hasattr(exc, "message_dict") else exc.messages)
#     except IntegrityError:
#         return _save_error("Une recette portant ce nom existe déjà.")
#     return JsonResponse(_recipe_data(recipe), status=201)
#
# @csrf_exempt
# @require_http_methods(["POST", "PUT", "PATCH"])
# def RecipeUpdate(request, name: str):
#     data, error = _request_data(request)
#     if error:
#         return error
#
#     recipe = get_object_or_404(Recipe, recipe_title__iexact=name)
#     writable_fields = {
#         field.name for field in Recipe._meta.fields
#         if field.name not in {"id", "vote_count"}
#     }
#     for field, value in data.items():
#         if field in writable_fields:
#             setattr(recipe, field, value)
#     try:
#         recipe.full_clean()
#         recipe.save()
#     except ValidationError as exc:
#         return _save_error(exc.message_dict if hasattr(exc, "message_dict") else exc.messages)
#     except IntegrityError:
#         return _save_error("Une recette portant ce nom existe déjà.")
#     return JsonResponse(_recipe_data(recipe))
#
# @csrf_exempt
# @require_POST
# def RecipeVoteView(request, name: str):
#     data, error = _request_data(request)
#     if error:
#         return error
#
#     with transaction.atomic():
#         recipe = get_object_or_404(
#             Recipe.objects.select_for_update(), recipe_title__iexact=name
#         )
#         vote = data.get("rating")
#         if vote is not None:
#             try:
#                 vote = float(vote)
#             except (TypeError, ValueError):
#                 return _save_error("La note doit être un nombre entre 0 et 5.")
#             if not 0 <= vote <= 5:
#                 return _save_error("La note doit être un nombre entre 0 et 5.")
#             recipe.rating = (
#                 recipe.rating * recipe.vote_count + vote
#             ) / (recipe.vote_count + 1)
#         recipe.vote_count += 1
#         recipe.save(update_fields=["vote_count", "rating"])
#     return JsonResponse(_recipe_data(recipe))
#
#
# @require_http_methods(["POST", "DELETE"])
# def RecipeDeleteByName(request, name: str):
#     recipe = get_object_or_404(Recipe, recipe_title__iexact=name)
#     recipe.delete()
#     return JsonResponse({"message": "Recipe successfully deleted"})
#
#
# @require_GET
# def RecipeListToCSV(request):
#     response = StreamingHttpResponse(
#         recipe_csv_rows(Recipe.objects.all().iterator()),
#         content_type="text/csv; charset=utf-8",
#     )
#     response["Content-Disposition"] = 'attachment; filename="recipes.csv"'
#     return response
#
# @csrf_exempt
# def login_view(request):
#     if request.method != 'POST':
#         return JsonResponse({'ERROR': 'bad method'}, status=405)
#
#     data = json.loads(request.body)
#     if data.get('username') == 'admin' and data.get('password') == 'password':
#         return JsonResponse({'SUCCESS': True})
#     return JsonResponse({'SUCCESS': False}, status=401)