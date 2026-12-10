from django.urls import path
from . import views

urlpatterns = [
    path('recipes/', views.RecipeListView.as_view(), name='recipe-list'),
    path('recipes/byName/<str:name>/', views.RecipeByNameView.as_view(), name='recipe-by-name'),
    path('recipes/byAuthor/<str:author>/', views.RecipeListByAuthorView.as_view(), name='recipe-list-by-author'),
    path('recipes/byCategory/<str:category>/', views.RecipeListByCategoryView.as_view(), name='recipe-list-by-category'),
    path('recipes/orderByRating/', views.RecipeListByRating.as_view(), name='recipe-list-by-rating'),
    path('recipes/orderByPreptime/', views.RecipeListByPrepTime.as_view(), name='recipe-list-by-preptime'),
    path('recipes/new/', views.RecipeNewView.as_view(), name='recipe-new'),
    path('recipes/<str:name>/update/', views.RecipeUpdateView.as_view(), name='recipe-update'),
    path('recipes/<str:name>/vote/', views.RecipeVoteView.as_view(), name='recipe-vote'),
    path('recipes/<str:name>/delete/', views.RecipeDeleteView.as_view(), name='recipe-delete'),
    path('recipes/export/csv/', views.RecipeListToCSVView.as_view(), name='recipe-export-csv'),
    # path('login/', views.LoginView.as_view(), name='login')
]