from django.contrib import admin
from .models import FuelRate, FuelEntry

@admin.register(FuelRate)
class FuelRateAdmin(admin.ModelAdmin):
    list_display = (
        "fuel_type",
        "price_per_liter",
        "updated_at",
    )
    search_fields = (
        "fuel_type",
    )

@admin.register(FuelEntry)
class FuelEntryAdmin(admin.ModelAdmin):
    list_display = (
        "vehicle",
        "driver",
        "fuel_type",
        "quantity_liters",
        "price_per_liter",
        "total_amount",
        "odometer_reading",
        "date",
    )
    list_filter = (
        "fuel_type",
        "date",
    )
    search_fields = ( "vehicle__vehicle_number", "driver__driver_name", )