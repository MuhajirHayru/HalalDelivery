from django.urls import path
from . import favorites

urlpatterns = [
    path('', favorites.favorites_list, name='favorites-list'),
    path('add/', favorites.favorites_add, name='favorites-add'),
    path('<int:pk>/remove/', favorites.favorites_remove, name='favorites-remove'),
]
