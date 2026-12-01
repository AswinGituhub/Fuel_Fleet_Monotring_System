from django.urls import path
from . import views

urlpatterns = [
    path('vehicles/', views.VehicleListAPIView.as_view(), name='api_vehicle_list'),
    path('vehicles/create/', views.VehicleCreateAPIView.as_view(), name='api_vehicle_create'),
    path('fuel/', views.FuelEntryListAPIView.as_view(), name='api_fuel_list'),
    path('fuel/create/', views.FuelEntryCreateAPIView.as_view(), name='api_fuel_create'),
]
