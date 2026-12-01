from django.urls import path
from . import views

urlpatterns = [
    path("", views.fuel_list, name="fuel_list"),
    path("add/", views.add_fuel, name="add_fuel"),
    path("rates/", views.fuel_rates, name="fuel_rates"),
    path("calendar-data/", views.fuel_calendar_data, name="fuel_calendar_data"),
    path("<int:pk>/edit/", views.edit_fuel, name="edit_fuel"),
    path("<int:pk>/delete/", views.delete_fuel, name="delete_fuel"),
]