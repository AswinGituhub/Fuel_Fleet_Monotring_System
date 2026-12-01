import csv
from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Avg, Count, F
from apps.fuel.models import FuelEntry, FuelRate
from apps.vehicles.models import Vehicle
from apps.drivers.models import Driver
from apps.accounts.decorators import manager_required

@login_required
@manager_required
def daily_fuel_report(request):
    date_filter = request.GET.get('date')
    entries = FuelEntry.objects.select_related('vehicle', 'driver', 'fuel_rate').all()
    if date_filter:
        entries = entries.filter(date=date_filter)
    
    entries = entries.order_by('-date', '-created_at')

    total_qty = entries.aggregate(Sum('quantity_liters'))['quantity_liters__sum'] or 0
    total_cost = entries.aggregate(Sum('total_amount'))['total_amount__sum'] or 0

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="daily_fuel_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Date', 'Vehicle Number', 'Vehicle Name', 'Driver', 'Fuel Type', 'Quantity (L)', 'Price/L (₹)', 'Total Cost (₹)', 'Odometer'])
        for entry in entries:
            writer.writerow([
                entry.date,
                entry.vehicle.vehicle_number,
                entry.vehicle.vehicle_name,
                entry.driver.driver_name if entry.driver else 'N/A',
                entry.fuel_type,
                entry.quantity_liters,
                entry.price_per_liter,
                entry.total_amount,
                entry.odometer_reading
            ])
        return response

    return render(request, 'reports/daily_report.html', {
        'entries': entries,
        'date_filter': date_filter,
        'total_qty': total_qty,
        'total_cost': total_cost,
    })

@login_required
@manager_required
def monthly_fuel_report(request):
    year = request.GET.get('year')
    month = request.GET.get('month')

    entries = FuelEntry.objects.select_related('vehicle', 'driver')
    if year:
        entries = entries.filter(date__year=year)
    if month:
        entries = entries.filter(date__month=month)

    summary_by_vehicle = entries.values(
        'vehicle__vehicle_number', 'vehicle__vehicle_name', 'vehicle__vehicle_type'
    ).annotate(
        total_liters=Sum('quantity_liters'),
        total_cost=Sum('total_amount'),
        refuel_count=Count('id'),
        avg_odometer=Avg('odometer_reading')
    ).order_by('-total_cost')

    total_liters = entries.aggregate(Sum('quantity_liters'))['quantity_liters__sum'] or 0
    total_cost = entries.aggregate(Sum('total_amount'))['total_amount__sum'] or 0

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="monthly_fuel_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Vehicle Number', 'Vehicle Name', 'Type', 'Refuels', 'Total Liters', 'Total Spending (₹)'])
        for item in summary_by_vehicle:
            writer.writerow([
                item['vehicle__vehicle_number'],
                item['vehicle__vehicle_name'],
                item['vehicle__vehicle_type'],
                item['refuel_count'],
                item['total_liters'],
                item['total_cost']
            ])
        return response

    return render(request, 'reports/monthly_report.html', {
        'summary': summary_by_vehicle,
        'total_liters': total_liters,
        'total_cost': total_cost,
        'selected_year': year,
        'selected_month': month,
    })

@login_required
@manager_required
def vehicle_fuel_report(request):
    vehicle_id = request.GET.get('vehicle_id')
    vehicles = Vehicle.objects.all().order_by('vehicle_number')
    selected_vehicle = None
    entries = []
    total_liters = 0
    total_cost = 0

    if vehicle_id:
        selected_vehicle = Vehicle.objects.filter(id=vehicle_id).first()
        if selected_vehicle:
            entries = FuelEntry.objects.filter(vehicle=selected_vehicle).select_related('driver').order_by('-date')
            total_liters = entries.aggregate(Sum('quantity_liters'))['quantity_liters__sum'] or 0
            total_cost = entries.aggregate(Sum('total_amount'))['total_amount__sum'] or 0

    if request.GET.get('export') == 'csv' and selected_vehicle:
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="vehicle_{selected_vehicle.vehicle_number}_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Date', 'Driver', 'Odometer', 'Quantity (L)', 'Price/L (₹)', 'Total Amount (₹)'])
        for entry in entries:
            writer.writerow([
                entry.date,
                entry.driver.driver_name if entry.driver else 'N/A',
                entry.odometer_reading,
                entry.quantity_liters,
                entry.price_per_liter,
                entry.total_amount
            ])
        return response

    return render(request, 'reports/vehicle_report.html', {
        'vehicles': vehicles,
        'selected_vehicle': selected_vehicle,
        'entries': entries,
        'total_liters': total_liters,
        'total_cost': total_cost,
    })
