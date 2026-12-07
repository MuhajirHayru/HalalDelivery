from django.urls import path
from . import views

urlpatterns = [
    path('addresses/', views.addresses_list, name='addresses-list'),
    path('addresses/create/', views.addresses_create, name='addresses-create'),
    path('addresses/<int:pk>/', views.addresses_detail, name='addresses-detail'),
    path('cities/', views.cities_list, name='cities-list'),
    path('geocode/', views.map_geocode, name='map-geocode'),
    path('reverse-geocode/', views.map_reverse_geocode, name='map-reverse-geocode'),
    path('directions/', views.map_directions, name='map-directions'),
    path('tiles/<int:z>/<int:x>/<int:y>.png', views.map_tile, name='map-tile'),
]
