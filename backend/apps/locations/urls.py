from django.urls import path
from . import views

urlpatterns = [
    path('addresses/', views.addresses_list, name='addresses-list'),
    path('addresses/create/', views.addresses_create, name='addresses-create'),
    path('addresses/<int:pk>/', views.addresses_detail, name='addresses-detail'),
    path('cities/', views.cities_list, name='cities-list'),
]
