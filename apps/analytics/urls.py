from django.urls import path
from . import views

urlpatterns = [
    path('', views.analytics_dashboard, name='analytics_dashboard'),
    path('predictions/', views.fuel_predictions, name='fuel_predictions'),
]
