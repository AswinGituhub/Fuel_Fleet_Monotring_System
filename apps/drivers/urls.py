from django.urls import path
from . import views

urlpatterns = [
    path("", views.driver_list, name="driver_list"),
    path("add/", views.add_driver, name="add_driver"),
    path("<int:pk>/", views.driver_detail, name="driver_detail"),
    path("<int:pk>/edit/", views.edit_driver, name="edit_driver"),
    path("<int:pk>/delete/", views.delete_driver, name="delete_driver"),
]