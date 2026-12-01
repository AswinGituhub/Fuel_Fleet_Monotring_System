import json
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Avg, Count, F
from django.utils import timezone
from datetime import timedelta, datetime

from apps.vehicles.models import Vehicle
from apps.fuel.models import FuelEntry
from apps.drivers.models import Driver

@login_required
def dashboard(request):
    vehicle_count = Vehicle.objects.count()
    fuel_count = FuelEntry.objects.count()
    driver_count = Driver.objects.count()

    total_liters = float(FuelEntry.objects.aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0)
    total_cost = float(FuelEntry.objects.aggregate(Sum("total_amount"))["total_amount__sum"] or 0)

    # Average Consumption L/day calculation
    first_entry = FuelEntry.objects.order_by("date").first()
    last_entry = FuelEntry.objects.order_by("-date").first()
    
    if first_entry and last_entry and first_entry.date != last_entry.date:
        days = max(1, (last_entry.date - first_entry.date).days)
        avg_daily_consumption = round(total_liters / days, 2)
    else:
        avg_daily_consumption = round(total_liters, 2)

    # Recent entries
    recent_entries = FuelEntry.objects.select_related("vehicle", "driver").order_by("-date", "-created_at")[:7]

    # Vehicle status distribution
    active_vehicles = Vehicle.objects.filter(status="Active").count()
    maintenance_vehicles = Vehicle.objects.filter(status="Maintenance").count()
    inactive_vehicles = Vehicle.objects.filter(status="Inactive").count()

    # Past 7 Days Consumption Chart Data
    chart_dates = []
    chart_liters = []
    chart_costs = []

    today = timezone.now().date()
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        d_str = d.strftime("%b %d")
        chart_dates.append(d_str)

        day_entries = FuelEntry.objects.filter(date=d)
        d_liters = float(day_entries.aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0)
        d_cost = float(day_entries.aggregate(Sum("total_amount"))["total_amount__sum"] or 0)

        chart_liters.append(d_liters)
        chart_costs.append(d_cost)

    # Vehicle Type breakdown chart data
    type_stats = Vehicle.objects.values('vehicle_type').annotate(count=Count('id')).order_by('vehicle_type')
    type_labels = [item['vehicle_type'] for item in type_stats]
    type_counts = [item['count'] for item in type_stats]

    return render(request, "dashboard/index.html", {
        "vehicle_count": vehicle_count,
        "fuel_count": fuel_count,
        "driver_count": driver_count,
        "total_liters": round(total_liters, 2),
        "total_cost": round(total_cost, 2),
        "avg_daily_consumption": avg_daily_consumption,
        "recent_entries": recent_entries,
        "active_vehicles": active_vehicles,
        "maintenance_vehicles": maintenance_vehicles,
        "inactive_vehicles": inactive_vehicles,
        "chart_dates_json": json.dumps(chart_dates),
        "chart_liters_json": json.dumps(chart_liters),
        "chart_costs_json": json.dumps(chart_costs),
        "type_labels_json": json.dumps(type_labels),
        "type_counts_json": json.dumps(type_counts),
    })