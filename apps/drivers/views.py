import csv
import io
import openpyxl
import openpyxl.styles
import openpyxl.utils
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.http import HttpResponse
from django.contrib import messages
from django.utils import timezone
from .models import Driver
from .forms import DriverForm
from apps.fuel.models import FuelEntry
from apps.accounts.decorators import manager_required

@login_required
def driver_list(request):
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')

    drivers = Driver.objects.all()

    if search_query:
        drivers = drivers.filter(
            Q(driver_name__icontains=search_query) |
            Q(employee_id__icontains=search_query) |
            Q(license_number__icontains=search_query) |
            Q(phone__icontains=search_query)
        )

    if status_filter:
        drivers = drivers.filter(status=status_filter)

    drivers = drivers.order_by("driver_name")

    # Export Handler
    export_format = request.GET.get('export', '')
    if export_format in ['csv', 'excel', 'xlsx', 'pdf']:
        if export_format == 'csv':
            return _export_drivers_csv(drivers)
        elif export_format in ['excel', 'xlsx']:
            return _export_drivers_excel(drivers)
        elif export_format == 'pdf':
            return _export_drivers_pdf(drivers)

    return render(request, "drivers/driver_list.html", {
        "drivers": drivers,
        "search_query": search_query,
        "status_filter": status_filter,
        "status_choices": Driver.STATUS_CHOICES,
    })

def _export_drivers_csv(drivers):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="fleet_drivers_directory_{timezone.now().strftime("%Y%m%d")}.csv"'
    writer = csv.writer(response)
    writer.writerow(['Emp ID', 'Driver Name', 'License Number', 'Phone', 'Joining Date', 'Status', 'Address'])
    for d in drivers:
        writer.writerow([
            d.employee_id or 'N/A',
            d.driver_name,
            d.license_number,
            d.phone,
            d.joining_date.strftime('%Y-%m-%d') if d.joining_date else 'N/A',
            d.status,
            d.address or 'N/A'
        ])
    return response

def _export_drivers_excel(drivers):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Fleet Drivers"

    header_fill = openpyxl.styles.PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
    header_font = openpyxl.styles.Font(color="FFFFFF", bold=True, size=11)
    
    headers = ['Emp ID', 'Driver Name', 'License Number', 'Phone', 'Joining Date', 'Status', 'Address']
    ws.append(headers)
    
    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = openpyxl.styles.Alignment(horizontal="center", vertical="center")

    for d in drivers:
        ws.append([
            d.employee_id or 'N/A',
            d.driver_name,
            d.license_number,
            d.phone,
            d.joining_date.strftime('%Y-%m-%d') if d.joining_date else 'N/A',
            d.status,
            d.address or 'N/A'
        ])

    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 4, 14)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="fleet_drivers_directory_{timezone.now().strftime("%Y%m%d")}.xlsx"'
    wb.save(response)
    return response

def _export_drivers_pdf(drivers):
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

    elements.append(Paragraph("FUEL_CAT Fleet Drivers Directory Report", title_style))
    elements.append(Paragraph(f"Generated on: {timezone.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    elements.append(Spacer(1, 14))

    table_data = [['Emp ID', 'Driver Name', 'License No.', 'Phone', 'Joining Date', 'Status']]
    for d in drivers:
        table_data.append([
            d.employee_id or 'N/A',
            d.driver_name,
            d.license_number,
            d.phone,
            d.joining_date.strftime('%Y-%m-%d') if d.joining_date else 'N/A',
            d.status
        ])

    t = Table(table_data, colWidths=[70, 140, 110, 95, 80, 55])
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
        ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
        ('ALIGN', (5, 1), (5, -1), 'CENTER'),
    ]))

    elements.append(t)
    doc.build(elements)

    pdf = buffer.getvalue()
    buffer.close()
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="fleet_drivers_directory_{timezone.now().strftime("%Y%m%d")}.pdf"'
    response.write(pdf)
    return response

@login_required
def driver_detail(request, pk):
    driver = get_object_or_404(Driver, pk=pk)
    fuel_entries = FuelEntry.objects.filter(driver=driver).select_related('vehicle').order_by('-date')

    total_liters = fuel_entries.aggregate(Sum('quantity_liters'))['quantity_liters__sum'] or 0
    total_cost = fuel_entries.aggregate(Sum('total_amount'))['total_amount__sum'] or 0

    return render(request, "drivers/driver_detail.html", {
        "driver": driver,
        "fuel_entries": fuel_entries,
        "total_liters": total_liters,
        "total_cost": total_cost,
    })

@login_required
@manager_required
def add_driver(request):
    if request.method == "POST":
        form = DriverForm(request.POST)
        if form.is_valid():
            driver = form.save()
            messages.success(request, f"Driver {driver.driver_name} added successfully.")
            return redirect("driver_list")
    else:
        form = DriverForm()

    return render(request, "drivers/add_driver.html", {
        "form": form,
        "title": "Add Driver"
    })

@login_required
@manager_required
def edit_driver(request, pk):
    driver = get_object_or_404(Driver, pk=pk)

    if request.method == "POST":
        form = DriverForm(request.POST, instance=driver)
        if form.is_valid():
            form.save()
            messages.success(request, f"Driver {driver.driver_name} updated.")
            return redirect("driver_list")
    else:
        form = DriverForm(instance=driver)

    return render(request, "drivers/edit_driver.html", {
        "form": form,
        "driver": driver,
        "title": "Edit Driver"
    })

@login_required
@manager_required
def delete_driver(request, pk):
    driver = get_object_or_404(Driver, pk=pk)

    if request.method == "POST":
        name = driver.driver_name
        driver.delete()
        messages.info(request, f"Driver {name} deleted.")
        return redirect("driver_list")

    return render(request, "drivers/delete_driver.html", {
        "driver": driver
    })