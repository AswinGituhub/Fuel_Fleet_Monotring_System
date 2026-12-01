from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("", include("apps.dashboard.urls")),
    path("vehicles/", include("apps.vehicles.urls")),
    path("fuel/", include("apps.fuel.urls")),
    path("drivers/", include("apps.drivers.urls")),
    path("reports/", include("apps.reports.urls")),
    path("analytics/", include("apps.analytics.urls")),
    path("api/", include("apps.api.urls")),
]