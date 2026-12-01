from django.contrib import admin
from .models import Vehicle

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle_number",
        "vehicle_name",
        "vehicle_type",
        "fuel_type",
        "tank_capacity",
        "status",
        "created_at",
    )

    search_fields = (
        "vehicle_number",
        "vehicle_name",
        "manufacturer",
        "model",
    )

    list_filter = (
        "vehicle_type",
        "fuel_type",
        "status",
    )