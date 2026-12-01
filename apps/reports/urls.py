from django.urls import path
from . import views

urlpatterns = [
    path('daily/', views.daily_fuel_report, name='daily_fuel_report'),
    path('monthly/', views.monthly_fuel_report, name='monthly_fuel_report'),
    path('vehicle-wise/', views.vehicle_fuel_report, name='vehicle_fuel_report'),
]
