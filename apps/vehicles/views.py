import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Avg, Max
from django.contrib import messages
from .models import Vehicle
from .forms import VehicleForm
from apps.fuel.models import FuelEntry
from apps.accounts.decorators import manager_required

@login_required
def vehicle_list(request):
    search_query = request.GET.get('search', '')
    type_filter = request.GET.get('type', '')
    status_filter = request.GET.get('status', '')
    sort_by = request.GET.get('sort', 'vehicle_number')

    vehicles = Vehicle.objects.all()

    if search_query:
        vehicles = vehicles.filter(
            Q(vehicle_number__icontains=search_query) |
            Q(vehicle_name__icontains=search_query) |
            Q(manufacturer__icontains=search_query) |
            Q(model__icontains=search_query)
        )

    if type_filter:
        vehicles = vehicles.filter(vehicle_type=type_filter)

    if status_filter:
        vehicles = vehicles.filter(status=status_filter)

    vehicles = vehicles.order_by(sort_by)

    # Export CSV
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="vehicles_list.csv"'
        writer = csv.writer(response)
        writer.writerow(['Vehicle Number', 'Name', 'Type', 'Fuel Type', 'Tank Capacity (L)', 'Odometer', 'Status'])
        for v in vehicles:
            writer.writerow([v.vehicle_number, v.vehicle_name, v.vehicle_type, v.fuel_type, v.tank_capacity, v.odometer, v.status])
        return response

    paginator = Paginator(vehicles, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "vehicles/vehicle_list.html", {
        "page_obj": page_obj,
        "search_query": search_query,
        "type_filter": type_filter,
        "status_filter": status_filter,
        "sort_by": sort_by,
        "vehicle_types": Vehicle.VEHICLE_TYPES,
        "status_choices": Vehicle.STATUS_CHOICES,
    })

@login_required
def vehicle_detail(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    fuel_entries = FuelEntry.objects.filter(vehicle=vehicle).select_related('driver').order_by('-date')

    total_consumed = fuel_entries.aggregate(Sum('quantity_liters'))['quantity_liters__sum'] or 0
    total_cost = fuel_entries.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    last_refuel = fuel_entries.first()

    # Calculate mileage estimate
    refuel_count = fuel_entries.count()
    avg_mileage = 0
    if refuel_count > 0 and total_consumed > 0:
        max_odo = fuel_entries.aggregate(Max('odometer_reading'))['odometer_reading__max'] or vehicle.odometer
        avg_mileage = round(float(max_odo / total_consumed), 2) if total_consumed > 0 else 0

    return render(request, "vehicles/vehicle_detail.html", {
        "vehicle": vehicle,
        "fuel_entries": fuel_entries,
        "total_consumed": total_consumed,
        "total_cost": total_cost,
        "last_refuel": last_refuel,
        "avg_mileage": avg_mileage,
    })

@login_required
@manager_required
def vehicle_create(request):
    if request.method == "POST":
        form = VehicleForm(request.POST)
        if form.is_valid():
            vehicle = form.save()
            messages.success(request, f"Vehicle {vehicle.vehicle_number} created successfully.")
            return redirect("vehicle_list")
    else:
        form = VehicleForm()

    return render(request, "vehicles/vehicle_form.html", {
        "form": form,
        "title": "Add Vehicle"
    })

@login_required
@manager_required
def vehicle_update(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == "POST":
        form = VehicleForm(request.POST, instance=vehicle)
        if form.is_valid():
            vehicle = form.save()
            messages.success(request, f"Vehicle {vehicle.vehicle_number} updated successfully.")
            return redirect("vehicle_list")
    else:
        form = VehicleForm(instance=vehicle)

    return render(request, "vehicles/vehicle_form.html", {
        "form": form,
        "vehicle": vehicle,
        "title": "Edit Vehicle"
    })

@login_required
@manager_required
def vehicle_delete(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == "POST":
        number = vehicle.vehicle_number
        vehicle.delete()
        messages.info(request, f"Vehicle {number} deleted.")
        return redirect("vehicle_list")

    return render(request, "vehicles/vehicle_confirm_delete.html", {
        "vehicle": vehicle
    })