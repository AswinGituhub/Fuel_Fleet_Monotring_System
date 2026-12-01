from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from .models import FuelEntry, FuelRate
from .forms import FuelEntryForm, FuelRateForm
from apps.vehicles.models import Vehicle
from apps.accounts.decorators import manager_required

@login_required
def fuel_list(request):
    search_query = request.GET.get('search', '')
    fuel_type_filter = request.GET.get('fuel_type', '')

    entries = FuelEntry.objects.select_related("vehicle", "driver", "fuel_rate").all()

    if search_query:
        entries = entries.filter(
            Q(vehicle__vehicle_number__icontains=search_query) |
            Q(vehicle__vehicle_name__icontains=search_query) |
            Q(driver__driver_name__icontains=search_query)
        )

    if fuel_type_filter:
        entries = entries.filter(fuel_type=fuel_type_filter)

    entries = entries.order_by("-date", "-created_at")

    total_liters = entries.aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0
    total_cost = entries.aggregate(Sum("total_amount"))["total_amount__sum"] or 0

    return render(request, "fuel/fuel_list.html", {
        "entries": entries,
        "search_query": search_query,
        "fuel_type_filter": fuel_type_filter,
        "total_liters": total_liters,
        "total_cost": total_cost,
        "fuel_types": Vehicle.FUEL_TYPES,
    })

@login_required
def add_fuel(request):
    if request.method == "POST":
        form = FuelEntryForm(request.POST)
        if form.is_valid():
            fuel_entry = form.save()
            messages.success(request, f"Refuel entry for {fuel_entry.vehicle.vehicle_number} saved. Total: ₹{fuel_entry.total_amount}")
            return redirect("fuel_list")
    else:
        form = FuelEntryForm()

    rates = {rate.fuel_type: float(rate.price_per_liter) for rate in FuelRate.objects.all()}
    latest_rates = FuelRate.objects.all().order_by('-updated_at')

    return render(request, "fuel/add_fuel.html", {
        "form": form,
        "rates": rates,
        "latest_rates": latest_rates,
    })

@login_required
def edit_fuel(request, pk):
    fuel = get_object_or_404(FuelEntry, pk=pk)

    if request.method == "POST":
        form = FuelEntryForm(request.POST, instance=fuel)
        if form.is_valid():
            fuel_entry = form.save()
            messages.success(request, f"Fuel entry updated successfully.")
            return redirect("fuel_list")
    else:
        form = FuelEntryForm(instance=fuel)

    return render(request, "fuel/edit_fuel.html", {
        "form": form,
        "fuel": fuel
    })

@login_required
def delete_fuel(request, pk):
    fuel = get_object_or_404(FuelEntry, pk=pk)

    if request.method == "POST":
        fuel.delete()
        messages.info(request, "Fuel entry removed.")
        return redirect("fuel_list")

    return render(request, "fuel/delete_fuel.html", {"fuel": fuel})

import csv
import json
from datetime import datetime, timedelta, date
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Avg, Max, Min, Count, Q, F
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.contrib.auth.models import User

from .models import FuelEntry, FuelRate
from .forms import FuelEntryForm, FuelRateForm
from apps.vehicles.models import Vehicle
from apps.drivers.models import Driver
from apps.accounts.decorators import manager_required

@login_required
def fuel_list(request):
    search_query = request.GET.get('search', '')
    fuel_type_filter = request.GET.get('fuel_type', '')

    entries = FuelEntry.objects.select_related("vehicle", "driver", "fuel_rate").all()

    if search_query:
        entries = entries.filter(
            Q(vehicle__vehicle_number__icontains=search_query) |
            Q(vehicle__vehicle_name__icontains=search_query) |
            Q(driver__driver_name__icontains=search_query)
        )

    if fuel_type_filter:
        entries = entries.filter(fuel_type=fuel_type_filter)

    entries = entries.order_by("-date", "-created_at")

    total_liters = entries.aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0
    total_cost = entries.aggregate(Sum("total_amount"))["total_amount__sum"] or 0

    return render(request, "fuel/fuel_list.html", {
        "entries": entries,
        "search_query": search_query,
        "fuel_type_filter": fuel_type_filter,
        "total_liters": total_liters,
        "total_cost": total_cost,
        "fuel_types": Vehicle.FUEL_TYPES,
    })

@login_required
def add_fuel(request):
    if request.method == "POST":
        form = FuelEntryForm(request.POST)
        if form.is_valid():
            fuel_entry = form.save()
            messages.success(request, f"Refuel entry for {fuel_entry.vehicle.vehicle_number} saved. Total: ₹{fuel_entry.total_amount}")
            return redirect("fuel_list")
    else:
        form = FuelEntryForm()

    rates = {rate.fuel_type: float(rate.price_per_liter) for rate in FuelRate.objects.all()}
    latest_rates = FuelRate.objects.all().order_by('-updated_at')

    return render(request, "fuel/add_fuel.html", {
        "form": form,
        "rates": rates,
        "latest_rates": latest_rates,
    })

@login_required
def edit_fuel(request, pk):
    fuel = get_object_or_404(FuelEntry, pk=pk)

    if request.method == "POST":
        form = FuelEntryForm(request.POST, instance=fuel)
        if form.is_valid():
            fuel_entry = form.save()
            messages.success(request, f"Fuel entry updated successfully.")
            return redirect("fuel_list")
    else:
        form = FuelEntryForm(instance=fuel)

    return render(request, "fuel/edit_fuel.html", {
        "form": form,
        "fuel": fuel
    })

@login_required
def delete_fuel(request, pk):
    fuel = get_object_or_404(FuelEntry, pk=pk)

    if request.method == "POST":
        fuel.delete()
        messages.info(request, "Fuel entry removed.")
        return redirect("fuel_list")

    return render(request, "fuel/delete_fuel.html", {"fuel": fuel})

@login_required
def fuel_rates(request):
    today = timezone.now().date()
    user_is_manager = request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.is_manager)

    # 1. Handle POST to Add / Update baseline Fuel Rate
    if request.method == "POST":
        if not user_is_manager:
            messages.error(request, "Permission denied: Only managers and admins can update fuel rates.")
            return redirect("fuel_rates")

        form = FuelRateForm(request.POST)
        if form.is_valid():
            rate = form.save(commit=False)
            rate.updated_by = request.user
            rate.save()
            messages.success(request, f"Successfully updated fuel rate for {rate.fuel_type} to ₹{rate.price_per_liter}/L.")
            return redirect("fuel_rates")
    else:
        form = FuelRateForm()

    # 2. Parse Date & Filter Parameters
    preset = request.GET.get("preset", "all_time")
    start_date_str = request.GET.get("start_date", "")
    end_date_str = request.GET.get("end_date", "")
    fuel_type_filter = request.GET.get("fuel_type", "")
    vehicle_filter = request.GET.get("vehicle_id", "")
    driver_filter = request.GET.get("driver_id", "")
    min_price_str = request.GET.get("min_price", "")
    max_price_str = request.GET.get("max_price", "")
    user_filter = request.GET.get("updated_by", "")
    sort_by = request.GET.get("sort_by", "date_desc")

    start_date = None
    end_date = None

    # Handle presets
    if preset == "today":
        start_date = today
        end_date = today
    elif preset == "yesterday":
        start_date = today - timedelta(days=1)
        end_date = today - timedelta(days=1)
    elif preset == "last_7_days":
        start_date = today - timedelta(days=6)
        end_date = today
    elif preset == "last_30_days":
        start_date = today - timedelta(days=29)
        end_date = today
    elif preset == "this_month":
        start_date = today.replace(day=1)
        end_date = today
    elif preset == "previous_month":
        first_of_this_month = today.replace(day=1)
        last_of_prev_month = first_of_this_month - timedelta(days=1)
        start_date = last_of_prev_month.replace(day=1)
        end_date = last_of_prev_month
    elif preset == "custom":
        if start_date_str:
            try:
                start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            except ValueError:
                start_date = None
        if end_date_str:
            try:
                end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            except ValueError:
                end_date = None

    # Base Querysets
    rates_qs = FuelRate.objects.select_related("updated_by").all()
    entries_qs = FuelEntry.objects.select_related("vehicle", "driver", "fuel_rate").all()

    # Apply date filters
    if start_date:
        rates_qs = rates_qs.filter(updated_at__date__gte=start_date)
        entries_qs = entries_qs.filter(date__gte=start_date)
    if end_date:
        rates_qs = rates_qs.filter(updated_at__date__lte=end_date)
        entries_qs = entries_qs.filter(date__lte=end_date)

    # Apply other filters
    if fuel_type_filter:
        rates_qs = rates_qs.filter(fuel_type=fuel_type_filter)
        entries_qs = entries_qs.filter(fuel_type=fuel_type_filter)
    if vehicle_filter:
        entries_qs = entries_qs.filter(vehicle_id=vehicle_filter)
    if driver_filter:
        entries_qs = entries_qs.filter(driver_id=driver_filter)
    if min_price_str:
        try:
            min_p = float(min_price_str)
            rates_qs = rates_qs.filter(price_per_liter__gte=min_p)
            entries_qs = entries_qs.filter(price_per_liter__gte=min_p)
        except ValueError:
            pass
    if max_price_str:
        try:
            max_p = float(max_price_str)
            rates_qs = rates_qs.filter(price_per_liter__lte=max_p)
            entries_qs = entries_qs.filter(price_per_liter__lte=max_p)
        except ValueError:
            pass
    if user_filter:
        rates_qs = rates_qs.filter(updated_by_id=user_filter)

    # Sorting for rate history
    if sort_by == "date_asc":
        rates_qs = rates_qs.order_by("updated_at")
    elif sort_by == "fuel_type":
        rates_qs = rates_qs.order_by("fuel_type", "-updated_at")
    elif sort_by == "price_desc":
        rates_qs = rates_qs.order_by("-price_per_liter", "-updated_at")
    elif sort_by == "price_asc":
        rates_qs = rates_qs.order_by("price_per_liter", "-updated_at")
    else:  # date_desc
        rates_qs = rates_qs.order_by("-updated_at")

    # CSV Export Handler
    export_format = request.GET.get("export", "")
    if export_format:
        return _handle_csv_export(export_format, rates_qs, entries_qs, today)

    # 3. Compute KPI Cards Data
    # Latest rate for each fuel type across whole system
    latest_rates = {}
    for ft, _ in FuelRate.FUEL_TYPES:
        latest = FuelRate.objects.filter(fuel_type=ft).order_by("-updated_at").first()
        latest_rates[ft] = latest.price_per_liter if latest else 0.00

    # Highest & Lowest Price
    all_rates_qs = rates_qs if rates_qs.exists() else FuelRate.objects.all()
    highest_rate_obj = all_rates_qs.order_by("-price_per_liter").first()
    lowest_rate_obj = all_rates_qs.order_by("price_per_liter").first()

    # Average Fuel Price
    avg_fuel_price = all_rates_qs.aggregate(Avg("price_per_liter"))["price_per_liter__avg"] or 0.00

    # Price Changes (Today, Weekly, Monthly)
    # Today's change
    rates_today = FuelRate.objects.filter(updated_at__date=today).order_by("-updated_at")
    rates_yesterday = FuelRate.objects.filter(updated_at__date=today - timedelta(days=1)).order_by("-updated_at")
    today_change = 0.0
    if rates_today.exists() and rates_yesterday.exists():
        today_change = float(rates_today.first().price_per_liter - rates_yesterday.first().price_per_liter)

    # Weekly & Monthly change
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    rate_now = FuelRate.objects.all().order_by("-updated_at").first()
    rate_week = FuelRate.objects.filter(updated_at__date__lte=week_ago).order_by("-updated_at").first()
    rate_month = FuelRate.objects.filter(updated_at__date__lte=month_ago).order_by("-updated_at").first()

    weekly_change = (float(rate_now.price_per_liter - rate_week.price_per_liter)) if (rate_now and rate_week) else 0.0
    monthly_change = (float(rate_now.price_per_liter - rate_month.price_per_liter)) if (rate_now and rate_month) else 0.0

    today_change_abs = abs(today_change)
    weekly_change_abs = abs(weekly_change)
    monthly_change_abs = abs(monthly_change)

    # 4. Fuel Price History Timeline Log Processing (with previous price, diff, indicator)
    history_logs = []
    # Get all rates in chronological order to find previous rate per fuel type
    all_chronological_rates = list(FuelRate.objects.select_related("updated_by").all().order_by("updated_at"))
    
    # Map previous rate for each rate
    prev_map = {}
    last_seen_by_type = {}
    for r in all_chronological_rates:
        if r.fuel_type in last_seen_by_type:
            prev_map[r.id] = last_seen_by_type[r.fuel_type]
        else:
            prev_map[r.id] = None
        last_seen_by_type[r.fuel_type] = r

    for r in rates_qs:
        prev_r = prev_map.get(r.id)
        if prev_r:
            prev_price = prev_r.price_per_liter
            diff = float(r.price_per_liter - prev_price)
            pct = ((diff / float(prev_price)) * 100) if prev_price > 0 else 0.0
            if diff > 0:
                indicator = "increase"
                badge_class = "success"
                icon = "fa-arrow-up"
            elif diff < 0:
                indicator = "decrease"
                badge_class = "danger"
                icon = "fa-arrow-down"
            else:
                indicator = "unchanged"
                badge_class = "secondary"
                icon = "fa-minus"
        else:
            prev_price = None
            diff = 0.0
            pct = 0.0
            indicator = "initial"
            badge_class = "info"
            icon = "fa-info-circle"

        history_logs.append({
            "id": r.id,
            "fuel_type": r.fuel_type,
            "price_per_liter": r.price_per_liter,
            "updated_at": r.updated_at,
            "updated_by": r.updated_by,
            "previous_price": prev_price,
            "difference": diff,
            "abs_difference": abs(diff),
            "percentage_change": abs(pct),
            "indicator": indicator,
            "badge_class": badge_class,
            "icon": icon,
        })

    # 5. Fuel Consumption Analytics (from FuelEntry)
    total_dispensed = entries_qs.aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0.00
    total_cost = entries_qs.aggregate(Sum("total_amount"))["total_amount__sum"] or 0.00
    entry_count = entries_qs.count()
    avg_consumption_per_entry = (total_dispensed / entry_count) if entry_count > 0 else 0.00

    # Dispensed Today / Week / Month
    dispensed_today = FuelEntry.objects.filter(date=today).aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0.00
    dispensed_this_week = FuelEntry.objects.filter(date__gte=today - timedelta(days=6)).aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0.00
    dispensed_this_month = FuelEntry.objects.filter(date__gte=today.replace(day=1)).aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0.00

    # 6. Vehicle Analytics
    top_vehicles = (
        entries_qs.values(
            "vehicle__id", "vehicle__vehicle_number", "vehicle__vehicle_name", "vehicle__vehicle_type"
        )
        .annotate(
            total_liters=Sum("quantity_liters"),
            total_spending=Sum("total_amount"),
            refuel_count=Count("id")
        )
        .order_by("-total_liters")[:10]
    )

    # Highest Fuel Consumption Per Day (single day vehicle peak)
    highest_daily_entry = (
        entries_qs.values(
            "date", "vehicle__vehicle_number", "vehicle__vehicle_name", "fuel_type", "driver__driver_name"
        )
        .annotate(
            daily_liters=Sum("quantity_liters"),
            daily_cost=Sum("total_amount")
        )
        .order_by("-daily_liters")
        .first()
    )

    # 7. Time-Based Analytics (Daily, Weekly, Monthly Summary)
    # Daily Analytics (for today or single selected date)
    target_date = end_date or today
    daily_entries = FuelEntry.objects.filter(date=target_date)
    daily_stats = {
        "date": target_date,
        "transactions": daily_entries.count(),
        "liters": daily_entries.aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0.00,
        "cost": daily_entries.aggregate(Sum("total_amount"))["total_amount__sum"] or 0.00,
        "most_used_fuel": (
            daily_entries.values("fuel_type").annotate(c=Count("id")).order_by("-c").first()["fuel_type"]
            if daily_entries.exists() else "N/A"
        ),
        "most_active_vehicle": (
            daily_entries.values("vehicle__vehicle_number").annotate(c=Count("id")).order_by("-c").first()["vehicle__vehicle_number"]
            if daily_entries.exists() else "N/A"
        ),
        "most_active_driver": (
            daily_entries.values("driver__driver_name").annotate(c=Count("id")).order_by("-c").first()["driver__driver_name"]
            if daily_entries.filter(driver__isnull=False).exists() else "N/A"
        ),
    }

    # Weekly Analytics
    start_week = today - timedelta(days=6)
    weekly_entries = FuelEntry.objects.filter(date__gte=start_week, date__lte=today)
    weekly_stats = {
        "liters": weekly_entries.aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0.00,
        "cost": weekly_entries.aggregate(Sum("total_amount"))["total_amount__sum"] or 0.00,
        "avg_price": weekly_entries.aggregate(Avg("price_per_liter"))["price_per_liter__avg"] or 0.00,
    }

    # Monthly Analytics
    start_month = today.replace(day=1)
    monthly_entries = FuelEntry.objects.filter(date__gte=start_month, date__lte=today)
    monthly_stats = {
        "liters": monthly_entries.aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0.00,
        "cost": monthly_entries.aggregate(Sum("total_amount"))["total_amount__sum"] or 0.00,
        "avg_daily": (monthly_entries.aggregate(Sum("quantity_liters"))["quantity_liters__sum"] or 0) / max(today.day, 1),
    }

    # 8. Dynamic AI Smart Insights Panel Generator
    insights = []
    # Insight 1: Rate trends
    if abs(weekly_change) > 0:
        dir_text = "increased" if weekly_change > 0 else "decreased"
        insights.append({
            "type": "trend",
            "icon": "fa-chart-line",
            "color": "primary",
            "title": "Fuel Rate Volatility",
            "message": f"Average fuel prices have {dir_text} by ₹{abs(weekly_change):.2f}/L over the past 7 days."
        })
    else:
        insights.append({
            "type": "trend",
            "icon": "fa-circle-check",
            "color": "success",
            "title": "Price Stability",
            "message": "Baseline fuel prices have remained steady with 0.00% fluctuation over the selected window."
        })

    # Insight 2: Vehicle Consumption
    if top_vehicles.exists():
        top_v = top_vehicles[0]
        pct_of_total = (top_v['total_liters'] / total_dispensed * 100) if total_dispensed > 0 else 0
        insights.append({
            "type": "vehicle",
            "icon": "fa-truck-field",
            "color": "warning",
            "title": "Top Fleet Consumer",
            "message": f"Vehicle {top_v['vehicle__vehicle_number']} ({top_v['vehicle__vehicle_name']}) accounted for {pct_of_total:.1f}% of total fuel dispensed ({top_v['total_liters']} L)."
        })

    # Insight 3: Cost Efficiency
    if latest_rates:
        min_fuel = min(latest_rates.items(), key=lambda x: x[1] if x[1] > 0 else 99999)
        insights.append({
            "type": "cost",
            "icon": "fa-coins",
            "color": "info",
            "title": "Lowest Cost Fuel Baseline",
            "message": f"{min_fuel[0]} offers the most cost-effective baseline rate at ₹{min_fuel[1]:.2f}/L."
        })

    # Insight 4: Dispensing Volume
    insights.append({
        "type": "volume",
        "icon": "fa-gas-pump",
        "color": "secondary",
        "title": "Fleet Consumption Summary",
        "message": f"A total of {total_dispensed:,.2f} Liters of fuel was dispensed across {entry_count} refuel transactions, totaling ₹{total_cost:,.2f}."
    })

    # 9. Prepare JSON Datasets for Chart.js Charts
    # Chart 1: Price Trend Line Chart (grouped by date and fuel type)
    rate_history_all = FuelRate.objects.order_by("updated_at")
    trend_dates_set = sorted(list(set(r.updated_at.strftime("%Y-%m-%d") for r in rate_history_all)))
    
    chart_price_trend = {
        "labels": trend_dates_set,
        "diesel": [],
        "petrol": [],
        "cng": [],
    }
    for d in trend_dates_set:
        d_val = FuelRate.objects.filter(fuel_type="Diesel", updated_at__date__lte=d).order_by("-updated_at").first()
        p_val = FuelRate.objects.filter(fuel_type="Petrol", updated_at__date__lte=d).order_by("-updated_at").first()
        c_val = FuelRate.objects.filter(fuel_type="CNG", updated_at__date__lte=d).order_by("-updated_at").first()
        chart_price_trend["diesel"].append(float(d_val.price_per_liter) if d_val else None)
        chart_price_trend["petrol"].append(float(p_val.price_per_liter) if p_val else None)
        chart_price_trend["cng"].append(float(c_val.price_per_liter) if c_val else None)

    # Chart 2: Average Fuel Price Bar Chart
    chart_avg_price = {
        "labels": ["Diesel", "Petrol", "CNG"],
        "data": [
            float(FuelRate.objects.filter(fuel_type="Diesel").aggregate(Avg("price_per_liter"))["price_per_liter__avg"] or 0),
            float(FuelRate.objects.filter(fuel_type="Petrol").aggregate(Avg("price_per_liter"))["price_per_liter__avg"] or 0),
            float(FuelRate.objects.filter(fuel_type="CNG").aggregate(Avg("price_per_liter"))["price_per_liter__avg"] or 0),
        ]
    }

    # Chart 3: Fuel Price Variation Area Chart
    chart_price_variation = {
        "labels": [h["updated_at"].strftime("%b %d %H:%M") for h in history_logs[::-1]],
        "data": [float(h["price_per_liter"]) for h in history_logs[::-1]],
    }

    # Chart 4: Monthly Price Comparison
    monthly_rates = (
        FuelRate.objects.values("updated_at__year", "updated_at__month", "fuel_type")
        .annotate(avg_p=Avg("price_per_liter"))
        .order_by("updated_at__year", "updated_at__month")
    )
    month_labels_set = sorted(list(set(f"{r['updated_at__year']}-{r['updated_at__month']:02d}" for r in monthly_rates)))
    chart_monthly = {
        "labels": month_labels_set,
        "diesel": [],
        "petrol": [],
        "cng": [],
    }
    for m in month_labels_set:
        yr, mo = map(int, m.split("-"))
        d_m = FuelRate.objects.filter(fuel_type="Diesel", updated_at__year=yr, updated_at__month=mo).aggregate(Avg("price_per_liter"))["price_per_liter__avg"]
        p_m = FuelRate.objects.filter(fuel_type="Petrol", updated_at__year=yr, updated_at__month=mo).aggregate(Avg("price_per_liter"))["price_per_liter__avg"]
        c_m = FuelRate.objects.filter(fuel_type="CNG", updated_at__year=yr, updated_at__month=mo).aggregate(Avg("price_per_liter"))["price_per_liter__avg"]
        chart_monthly["diesel"].append(float(d_m) if d_m else None)
        chart_monthly["petrol"].append(float(p_m) if p_m else None)
        chart_monthly["cng"].append(float(c_m) if c_m else None)

    # Chart 5: Vehicle Fuel Usage Trend
    chart_vehicle_usage = {
        "labels": [v["vehicle__vehicle_number"] for v in top_vehicles],
        "data": [float(v["total_liters"]) for v in top_vehicles],
    }

    # AJAX Response
    if request.headers.get("x-requested-with") == "XMLHttpRequest" or request.GET.get("ajax") == "1":
        return JsonResponse({
            "latest_rates": {k: float(v) for k, v in latest_rates.items()},
            "highest_price": float(highest_rate_obj.price_per_liter) if highest_rate_obj else 0.0,
            "lowest_price": float(lowest_rate_obj.price_per_liter) if lowest_rate_obj else 0.0,
            "avg_fuel_price": float(avg_fuel_price),
            "today_change": today_change,
            "weekly_change": weekly_change,
            "monthly_change": monthly_change,
            "total_dispensed": float(total_dispensed),
            "total_cost": float(total_cost),
            "insights": insights,
            "chart_price_trend": chart_price_trend,
            "chart_avg_price": chart_avg_price,
            "chart_price_variation": chart_price_variation,
            "chart_monthly": chart_monthly,
            "chart_vehicle_usage": chart_vehicle_usage,
        })

    # Available options for filter dropdowns
    vehicles = Vehicle.objects.all().order_by("vehicle_number")
    drivers = Driver.objects.all().order_by("driver_name")
    users = User.objects.filter(fuel_rates_updated__isnull=False).distinct()

    return render(request, "fuel/fuel_rates.html", {
        "form": form,
        "user_is_manager": user_is_manager,

        # Filter states
        "preset": preset,
        "start_date": start_date_str,
        "end_date": end_date_str,
        "fuel_type_filter": fuel_type_filter,
        "vehicle_filter": vehicle_filter,
        "driver_filter": driver_filter,
        "min_price": min_price_str,
        "max_price": max_price_str,
        "user_filter": user_filter,
        "sort_by": sort_by,

        # Dropdown options
        "vehicles": vehicles,
        "drivers": drivers,
        "users": users,
        "fuel_types": FuelRate.FUEL_TYPES,

        # Analytics KPIs
        "latest_rates": latest_rates,
        "highest_rate_obj": highest_rate_obj,
        "lowest_rate_obj": lowest_rate_obj,
        "avg_fuel_price": avg_fuel_price,
        "today_change": today_change,
        "weekly_change": weekly_change,
        "monthly_change": monthly_change,
        "today_change_abs": today_change_abs,
        "weekly_change_abs": weekly_change_abs,
        "monthly_change_abs": monthly_change_abs,

        # Consumption & Vehicle Analytics
        "total_dispensed": total_dispensed,
        "total_cost": total_cost,
        "avg_consumption_per_entry": avg_consumption_per_entry,
        "dispensed_today": dispensed_today,
        "dispensed_this_week": dispensed_this_week,
        "dispensed_this_month": dispensed_this_month,
        "top_vehicles": top_vehicles,
        "highest_daily_entry": highest_daily_entry,

        # Time Analytics
        "daily_stats": daily_stats,
        "weekly_stats": weekly_stats,
        "monthly_stats": monthly_stats,

        # Timeline log & Insights
        "history_logs": history_logs,
        "insights": insights,

        # Charts JSON
        "chart_price_trend_json": json.dumps(chart_price_trend),
        "chart_avg_price_json": json.dumps(chart_avg_price),
        "chart_price_variation_json": json.dumps(chart_price_variation),
        "chart_monthly_json": json.dumps(chart_monthly),
        "chart_vehicle_usage_json": json.dumps(chart_vehicle_usage),
    })

def _handle_csv_export(export_type, rates_qs, entries_qs, today):
    response = HttpResponse(content_type="text/csv")
    if export_type == "history":
        response["Content-Disposition"] = f'attachment; filename="fuel_rate_history_{today}.csv"'
        writer = csv.writer(response)
        writer.writerow(["ID", "Fuel Type", "Price Per Liter (INR)", "Date & Time", "Updated By"])
        for r in rates_qs:
            writer.writerow([
                r.id,
                r.fuel_type,
                r.price_per_liter,
                r.updated_at.strftime("%Y-%m-%d %H:%M:%S") if r.updated_at else "",
                r.updated_by.username if r.updated_by else "System"
            ])
    elif export_type in ["analytics", "report"]:
        response["Content-Disposition"] = f'attachment; filename="fuel_analytics_report_{today}.csv"'
        writer = csv.writer(response)
        writer.writerow(["Report", "Fuel Analytics Executive Summary"])
        writer.writerow(["Generated Date", today.strftime("%Y-%m-%d")])
        writer.writerow([])
        writer.writerow(["Fuel Type", "Latest Price (INR/L)", "Average Price (INR/L)"])
        for ft, _ in FuelRate.FUEL_TYPES:
            lat = FuelRate.objects.filter(fuel_type=ft).order_by("-updated_at").first()
            avg_p = FuelRate.objects.filter(fuel_type=ft).aggregate(Avg("price_per_liter"))["price_per_liter__avg"] or 0
            writer.writerow([ft, lat.price_per_liter if lat else 0.00, f"{avg_p:.2f}"])
        writer.writerow([])
        writer.writerow(["Vehicle Number", "Vehicle Name", "Refuels", "Total Liters", "Total Cost (INR)"])
        top_v = entries_qs.values("vehicle__vehicle_number", "vehicle__vehicle_name").annotate(
            t_liters=Sum("quantity_liters"), t_cost=Sum("total_amount"), c=Count("id")
        ).order_by("-t_liters")
        for v in top_v:
            writer.writerow([v["vehicle__vehicle_number"], v["vehicle__vehicle_name"], v["c"], v["t_liters"], v["t_cost"]])
    else:  # daily, weekly, monthly
        response["Content-Disposition"] = f'attachment; filename="fuel_entries_{export_type}_{today}.csv"'
        writer = csv.writer(response)
        writer.writerow(["Date", "Vehicle Number", "Vehicle Name", "Driver", "Fuel Type", "Quantity (L)", "Price/L (INR)", "Total Cost (INR)", "Odometer"])
        for e in entries_qs:
            writer.writerow([
                e.date,
                e.vehicle.vehicle_number,
                e.vehicle.vehicle_name,
                e.driver.driver_name if e.driver else "N/A",
                e.fuel_type,
                e.quantity_liters,
                e.price_per_liter,
                e.total_amount,
                e.odometer_reading
            ])
    return response

import calendar
from django.core.cache import cache

@login_required
def fuel_calendar_data(request):
    """
    Returns calendar analytics JSON data for the specified month and equipment category,
    or date drill-down refuel details if date parameter is provided.
    """
    today = timezone.now().date()
    
    # 1. Date drill-down detail request
    date_str = request.GET.get("date", "")
    if date_str:
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            return JsonResponse({"error": "Invalid date format"}, status=400)

        category_filter = request.GET.get("category", "")
        entries = FuelEntry.objects.filter(date=target_date).select_related("vehicle", "driver", "fuel_rate")
        if category_filter:
            entries = entries.filter(vehicle__vehicle_type=category_filter)

        refuel_list = []
        for e in entries:
            refuel_list.append({
                "id": e.id,
                "vehicle_number": e.vehicle.vehicle_number,
                "vehicle_name": e.vehicle.vehicle_name,
                "vehicle_type": e.vehicle.vehicle_type,
                "driver_name": e.driver.driver_name if e.driver else "N/A",
                "fuel_type": e.fuel_type,
                "quantity_liters": float(e.quantity_liters),
                "price_per_liter": float(e.price_per_liter),
                "total_amount": float(e.total_amount or 0.0),
                "odometer_reading": float(e.odometer_reading),
            })

        total_liters = sum(item["quantity_liters"] for item in refuel_list)
        total_cost = sum(item["total_amount"] for item in refuel_list)

        return JsonResponse({
            "date": date_str,
            "formatted_date": target_date.strftime("%d %B %Y"),
            "refuel_count": len(refuel_list),
            "total_liters": total_liters,
            "total_cost": total_cost,
            "refuels": refuel_list,
        })

    # 2. Month Calendar Overview Request
    year_param = request.GET.get("year", "")
    month_param = request.GET.get("month", "")
    category = request.GET.get("category", "")

    try:
        year = int(year_param) if year_param else today.year
        month = int(month_param) if month_param else today.month
    except ValueError:
        year = today.year
        month = today.month

    # Generate cache key
    clean_cat = category.replace(' ', '_') if category else 'all'
    cache_key = f"fuel_calendar_{year}_{month}_{clean_cat}"
    cached_response = cache.get(cache_key)
    if cached_response and not request.GET.get("nocache"):
        return JsonResponse(cached_response)

    # Number of days in month and starting weekday
    num_days = calendar.monthrange(year, month)[1]
    first_day_date = date(year, month, 1)
    last_day_date = date(year, month, num_days)
    first_weekday = first_day_date.weekday()  # 0 = Monday, 6 = Sunday

    # Query entries for month
    entries_qs = FuelEntry.objects.filter(date__gte=first_day_date, date__lte=last_day_date).select_related("vehicle")
    if category:
        entries_qs = entries_qs.filter(vehicle__vehicle_type=category)

    # Group data by date
    days_data_map = {}
    for d in range(1, num_days + 1):
        cur_d = date(year, month, d)
        days_data_map[cur_d] = {
            "date_str": cur_d.strftime("%Y-%m-%d"),
            "day_num": d,
            "total_liters": 0.0,
            "total_cost": 0.0,
            "max_rate": 0.0,
            "refuel_count": 0,
            "top_vehicle_number": "",
            "top_vehicle_name": "",
            "top_vehicle_liters": 0.0,
            "vehicle_usage_map": {},
        }

    for entry in entries_qs:
        e_date = entry.date
        if e_date in days_data_map:
            d_info = days_data_map[e_date]
            liters = float(entry.quantity_liters)
            cost = float(entry.total_amount or 0.0)
            rate = float(entry.price_per_liter)

            d_info["total_liters"] += liters
            d_info["total_cost"] += cost
            d_info["refuel_count"] += 1
            if rate > d_info["max_rate"]:
                d_info["max_rate"] = rate

            # Track vehicle liters
            v_key = (entry.vehicle.vehicle_number, entry.vehicle.vehicle_name)
            d_info["vehicle_usage_map"][v_key] = d_info["vehicle_usage_map"].get(v_key, 0.0) + liters

    # Calculate top vehicle and peak liters for heatmap
    month_peak_liters = 0.0
    for cur_d, d_info in days_data_map.items():
        if d_info["total_liters"] > month_peak_liters:
            month_peak_liters = d_info["total_liters"]

        if d_info["vehicle_usage_map"]:
            top_v = max(d_info["vehicle_usage_map"].items(), key=lambda x: x[1])
            d_info["top_vehicle_number"] = top_v[0][0]
            d_info["top_vehicle_name"] = top_v[0][1]
            d_info["top_vehicle_liters"] = top_v[1]

        # Max rate fallback from FuelRate if no entries on that day
        if d_info["max_rate"] == 0.0:
            day_rate = FuelRate.objects.filter(updated_at__date__lte=cur_d).order_by("-updated_at").first()
            if day_rate:
                d_info["max_rate"] = float(day_rate.price_per_liter)

        # Cleanup internal map
        del d_info["vehicle_usage_map"]

    # Assign heatmap intensity
    days_list = []
    for d in range(1, num_days + 1):
        cur_d = date(year, month, d)
        d_info = days_data_map[cur_d]
        liters = d_info["total_liters"]

        if liters == 0:
            intensity = "none"
        elif month_peak_liters > 0:
            ratio = liters / month_peak_liters
            if ratio >= 0.75:
                intensity = "peak"
            elif ratio >= 0.50:
                intensity = "high"
            elif ratio >= 0.25:
                intensity = "medium"
            else:
                intensity = "low"
        else:
            intensity = "low"

        d_info["intensity"] = intensity
        days_list.append(d_info)

    response_data = {
        "year": year,
        "month": month,
        "month_name": first_day_date.strftime("%B %Y"),
        "first_weekday": (first_weekday + 1) % 7,  # Sunday = 0
        "num_days": num_days,
        "peak_liters": month_peak_liters,
        "days": days_list,
        "equipment_category": category,
        "equipment_types": [choice[0] for choice in Vehicle.VEHICLE_TYPES],
    }

    # Cache response for 300 seconds
    cache.set(cache_key, response_data, 300)
    return JsonResponse(response_data)