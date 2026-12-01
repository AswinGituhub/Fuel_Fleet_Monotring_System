from django.contrib import admin
from .models import Driver

@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id",
        "driver_name",
        "license_number",
        "phone",
        "joining_date",
        "status",
    )

    list_filter = (
        "status",
        "joining_date",
    )

    search_fields = (
        "employee_id",
        "driver_name",
        "license_number",
        "phone",
    )

    ordering = (
        "driver_name",
    )