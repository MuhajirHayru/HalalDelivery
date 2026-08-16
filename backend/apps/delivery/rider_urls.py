from django.urls import path
from . import rider_views

urlpatterns = [
    path('me/', rider_views.rider_me, name='rider-me'),
    path('stats/', rider_views.rider_stats, name='rider-stats'),
    path('delivery-requests/', rider_views.rider_delivery_requests, name='rider-delivery-requests'),
    path('deliveries/', rider_views.rider_deliveries, name='rider-deliveries'),
    path('location/', rider_views.rider_location, name='rider-location'),
    path('deliveries/<int:pk>/accept/', rider_views.rider_delivery_accept, name='rider-delivery-accept'),
    path('deliveries/<int:pk>/reject/', rider_views.rider_delivery_reject, name='rider-delivery-reject'),
    path('deliveries/<int:pk>/status/', rider_views.rider_delivery_status, name='rider-delivery-status'),
    path('deliveries/<int:pk>/proof/', rider_views.rider_delivery_proof, name='rider-delivery-proof'),
]
