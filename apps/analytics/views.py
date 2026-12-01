import csv
import io
import openpyxl
import openpyxl.styles
import openpyxl.utils
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Avg, Count, Max, Min, Q
from django.http import HttpResponse
from django.utils import timezone
from datetime import timedelta

from apps.fuel.models import FuelEntry
from apps.vehicles.models import Vehicle
from apps.drivers.models import Driver
from apps.accounts.decorators import manager_required

@login_required
@manager_required
def analytics_dashboard(request):
    search_query = request.GET.get('driver_search', '')
    status_filter = request.GET.get('driver_status', '')

    # Total consumption by fuel type
    fuel_by_type = FuelEntry.objects.values('fuel_type').annotate(
        total_liters=Sum('quantity_liters'),
        total_cost=Sum('total_amount')
    ).order_by('-total_cost')

    # Total consumption by vehicle type
    vehicle_type_stats = FuelEntry.objects.values('vehicle__vehicle_type').annotate(
        total_liters=Sum('quantity_liters'),
        total_cost=Sum('total_amount'),
        vehicle_count=Count('vehicle', distinct=True)
    ).order_by('-total_cost')

    # Vehicle efficiency stats (Km per Liter estimation)
    vehicle_performance = []
    for vehicle in Vehicle.objects.all():
        entries = FuelEntry.objects.filter(vehicle=vehicle).order_by('date', 'id')
        refuels = entries.count()
        total_l = entries.aggregate(Sum('quantity_liters'))['quantity_liters__sum'] or 0
        total_c = entries.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        
        # Odometer delta
        max_odo = entries.aggregate(Max('odometer_reading'))['odometer_reading__max'] or vehicle.odometer
        min_odo = entries.aggregate(Min('odometer_reading'))['odometer_reading__min'] or 0
        distance = max(0, max_odo - min_odo)
        avg_km_per_l = round(float(distance / total_l), 2) if total_l > 0 and distance > 0 else 0

        vehicle_performance.append({
            'vehicle': vehicle,
            'refuels': refuels,
            'total_liters': total_l,
            'total_cost': total_c,
            'distance': distance,
            'efficiency': avg_km_per_l
        })

    # Drivers Analytics Data Calculation
    drivers_qs = Driver.objects.all()
    if search_query:
        drivers_qs = drivers_qs.filter(
            Q(driver_name__icontains=search_query) |
            Q(employee_id__icontains=search_query) |
            Q(license_number__icontains=search_query)
        )
    if status_filter:
        drivers_qs = drivers_qs.filter(status=status_filter)

    drivers_qs = drivers_qs.order_by('driver_name')

    driver_performance = []
    for driver in drivers_qs:
        d_entries = FuelEntry.objects.filter(driver=driver).select_related('vehicle')
        total_fuel = d_entries.aggregate(Sum('quantity_liters'))['quantity_liters__sum'] or 0.0
        total_trips = d_entries.count()
        
        # Determine assigned / most used vehicle
        most_used_v = (
            d_entries.values('vehicle__vehicle_number', 'vehicle__vehicle_name')
            .annotate(cnt=Count('id'))
            .order_by('-cnt')
            .first()
        )
        assigned_vehicle = f"{most_used_v['vehicle__vehicle_number']}" if most_used_v else "N/A"

        # Distance calculation from odometer readings
        max_odo = d_entries.aggregate(Max('odometer_reading'))['odometer_reading__max'] or 0
        min_odo = d_entries.aggregate(Min('odometer_reading'))['odometer_reading__min'] or 0
        total_distance = max(0, float(max_odo - min_odo))
        
        efficiency = round(total_distance / float(total_fuel), 2) if total_fuel > 0 and total_distance > 0 else 0.0

        driver_performance.append({
            'driver': driver,
            'driver_name': driver.driver_name,
            'employee_id': driver.employee_id or 'N/A',
            'assigned_vehicle': assigned_vehicle,
            'total_fuel': round(float(total_fuel), 2),
            'total_trips': total_trips,
            'total_distance': round(total_distance, 2),
            'efficiency': efficiency,
            'status': driver.status
        })

    # Export Handler for Drivers Analytics
    export_format = request.GET.get('export_driver', '') or request.GET.get('export', '')
    if export_format in ['csv', 'excel', 'xlsx', 'pdf']:
        if export_format == 'csv':
            return _export_drivers_csv(driver_performance)
        elif export_format in ['excel', 'xlsx']:
            return _export_drivers_excel(driver_performance)
        elif export_format == 'pdf':
            return _export_drivers_pdf(driver_performance)

    return render(request, 'analytics/analytics_dashboard.html', {
        'fuel_by_type': list(fuel_by_type),
        'vehicle_type_stats': list(vehicle_type_stats),
        'vehicle_performance': vehicle_performance,
        'driver_performance': driver_performance,
        'search_query': search_query,
        'status_filter': status_filter,
    })

def _export_drivers_csv(driver_performance):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="drivers_analytics_report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Driver Name', 'Employee ID', 'Vehicle Assigned', 'Total Fuel Used (L)', 'Total Trips', 'Total Distance (km)', 'Fuel Efficiency (km/L)', 'Status'])
    for d in driver_performance:
        writer.writerow([
            d['driver_name'],
            d['employee_id'],
            d['assigned_vehicle'],
            d['total_fuel'],
            d['total_trips'],
            d['total_distance'],
            d['efficiency'],
            d['status']
        ])
    return response

def _export_drivers_excel(driver_performance):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Drivers Analytics"

    header_fill = openpyxl.styles.PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
    header_font = openpyxl.styles.Font(color="FFFFFF", bold=True, size=11)
    
    headers = ['Driver Name', 'Employee ID', 'Vehicle Assigned', 'Total Fuel Used (L)', 'Total Trips', 'Total Distance (km)', 'Fuel Efficiency (km/L)', 'Status']
    ws.append(headers)
    
    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = openpyxl.styles.Alignment(horizontal="center", vertical="center")

    for d in driver_performance:
        ws.append([
            d['driver_name'],
            d['employee_id'],
            d['assigned_vehicle'],
            d['total_fuel'],
            d['total_trips'],
            d['total_distance'],
            d['efficiency'],
            d['status']
        ])

    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 4, 14)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="drivers_analytics_report.xlsx"'
    wb.save(response)
    return response

def _export_drivers_pdf(driver_performance):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    elements = []

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        textColor=colors.HexColor('#0D47A1'),
        spaceAfter=8
    )

    elements.append(Paragraph("FUEL_CAT Fleet Analytics - Drivers Performance Report", title_style))
    elements.append(Paragraph(f"Generated on: {timezone.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    elements.append(Spacer(1, 12))

    table_data = [['Driver Name', 'Emp ID', 'Vehicle', 'Fuel (L)', 'Trips', 'Distance', 'Efficiency', 'Status']]
    for d in driver_performance:
        table_data.append([
            d['driver_name'],
            d['employee_id'],
            d['assigned_vehicle'],
            f"{d['total_fuel']} L",
            str(d['total_trips']),
            f"{d['total_distance']} km",
            f"{d['efficiency']} km/L",
            d['status']
        ])

    t = Table(table_data, colWidths=[105, 60, 80, 65, 45, 75, 75, 50])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8FAFC')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E7EB')),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ALIGN', (3, 1), (-1, -1), 'CENTER'),
    ]))

    elements.append(t)
    doc.build(elements)

    pdf = buffer.getvalue()
    buffer.close()
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="drivers_analytics_report.pdf"'
    response.write(pdf)
    return response

@login_required
@manager_required
def fuel_predictions(request):
    predictions = []
    total_predicted_cost_next_month = 0

    vehicles = Vehicle.objects.filter(status='Active')
    for vehicle in vehicles:
        entries = FuelEntry.objects.filter(vehicle=vehicle).order_by('-date')
        if entries.count() >= 2:
            latest = entries[0]
            oldest = entries[entries.count() - 1]

            days_span = max(1, (latest.date - oldest.date).days)
            total_liters = float(entries.aggregate(Sum('quantity_liters'))['quantity_liters__sum'] or 0)
            avg_daily_liters = total_liters / days_span if days_span > 0 else 0
            
            # Predict next refuel in days based on tank capacity
            days_to_empty = round(float(vehicle.tank_capacity) / avg_daily_liters, 1) if avg_daily_liters > 0 else 7
            next_refuel_date = timezone.now().date() + timedelta(days=int(days_to_empty))
            
            estimated_monthly_liters = round(avg_daily_liters * 30, 2)
            avg_price = float(latest.price_per_liter) if latest.price_per_liter else 95.0
            estimated_monthly_cost = round(estimated_monthly_liters * avg_price, 2)
            total_predicted_cost_next_month += estimated_monthly_cost

            predictions.append({
                'vehicle': vehicle,
                'avg_daily_liters': round(avg_daily_liters, 2),
                'days_to_empty': days_to_empty,
                'next_refuel_date': next_refuel_date,
                'estimated_monthly_liters': estimated_monthly_liters,
                'estimated_monthly_cost': estimated_monthly_cost,
                'confidence': 'High' if entries.count() > 5 else 'Medium'
            })
        elif entries.count() == 1:
            entry = entries[0]
            estimated_monthly_liters = round(float(entry.quantity_liters) * 4, 2)
            avg_price = float(entry.price_per_liter) if entry.price_per_liter else 95.0
            estimated_monthly_cost = round(estimated_monthly_liters * avg_price, 2)
            total_predicted_cost_next_month += estimated_monthly_cost

            predictions.append({
                'vehicle': vehicle,
                'avg_daily_liters': round(float(entry.quantity_liters) / 7.0, 2),
                'days_to_empty': 7,
                'next_refuel_date': timezone.now().date() + timedelta(days=7),
                'estimated_monthly_liters': estimated_monthly_liters,
                'estimated_monthly_cost': estimated_monthly_cost,
                'confidence': 'Basic'
            })
        else:
            predictions.append({
                'vehicle': vehicle,
                'avg_daily_liters': 0,
                'days_to_empty': 'N/A',
                'next_refuel_date': 'No Data',
                'estimated_monthly_liters': 0,
                'estimated_monthly_cost': 0,
                'confidence': 'Insufficient Data'
            })

    return render(request, 'analytics/predictions.html', {
        'predictions': predictions,
        'total_predicted_cost_next_month': total_predicted_cost_next_month,
    })
