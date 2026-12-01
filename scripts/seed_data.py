import os
import sys
import django
import random
from datetime import timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.utils import timezone

from django.contrib.auth.models import User
from apps.accounts.models import UserProfile
from apps.vehicles.models import Vehicle
from apps.drivers.models import Driver
from apps.fuel.models import FuelRate, FuelEntry

print("Seeding Caterpillar Fleet Management Data...")

# 1. Superuser / Admin
admin_user, created = User.objects.get_or_create(username='admin')
if created:
    admin_user.set_password('admin123')
    admin_user.is_superuser = True
    admin_user.is_staff = True
    admin_user.save()
    admin_user.profile.role = 'Admin'
    admin_user.profile.save()
    print("Created superuser: admin / admin123")

# Manager
mgr_user, created = User.objects.get_or_create(username='manager')
if created:
    mgr_user.set_password('manager123')
    mgr_user.save()
    mgr_user.profile.role = 'Manager'
    mgr_user.profile.save()

# Operator
op_user, created = User.objects.get_or_create(username='operator')
if created:
    op_user.set_password('operator123')
    op_user.save()
    op_user.profile.role = 'Operator'
    op_user.profile.save()

# 2. Fuel Rates
rates = [
    ('Diesel', 94.50),
    ('Petrol', 102.20),
    ('CNG', 78.00),
]
rate_objs = {}
for ftype, price in rates:
    fr = FuelRate.objects.filter(fuel_type=ftype).first()
    if not fr:
        fr = FuelRate.objects.create(fuel_type=ftype, price_per_liter=price)
    else:
        fr.price_per_liter = price
        fr.save()
    rate_objs[ftype] = fr

# 3. Drivers
drivers_data = [
    ('EMP-101', 'John Caterpillar', 'DL-9823411', '+91 9876543210', 'Mining Site A', '2024-01-15'),
    ('EMP-102', 'Robert Vance', 'DL-8834912', '+91 9876543211', 'Quarry Yard 2', '2024-03-10'),
    ('EMP-103', 'Carlos Mendez', 'DL-7723914', '+91 9876543212', 'Site B Depot', '2024-05-01'),
    ('EMP-104', 'David Singh', 'DL-6612984', '+91 9876543213', 'Fleet Hub 1', '2024-06-20'),
]
driver_objs = []
for empid, name, lic, phone, addr, jdate in drivers_data:
    d, _ = Driver.objects.get_or_create(
        employee_id=empid,
        defaults={
            'driver_name': name,
            'license_number': lic,
            'phone': phone,
            'address': addr,
            'joining_date': jdate,
            'status': 'Active'
        }
    )
    driver_objs.append(d)

# 4. Vehicles
vehicles_data = [
    ('CAT-EX-330', 'CAT 330 Next Gen Excavator', 'Excavator', 'Diesel', 520.0, 4850, 'Active'),
    ('CAT-DZ-D6T', 'CAT D6T Heavy Dozer', 'Bulldozer', 'Diesel', 425.0, 6200, 'Active'),
    ('CAT-LD-950', 'CAT 950 Wheel Loader', 'Loader', 'Diesel', 320.0, 3100, 'Active'),
    ('CAT-GR-14M', 'CAT 14M Motor Grader', 'Grader', 'Diesel', 400.0, 5400, 'Maintenance'),
    ('CAT-DT-777', 'CAT 777 Off-Highway Dump Truck', 'Dump Truck', 'Diesel', 1140.0, 8900, 'Active'),
]
vehicle_objs = []
for vnum, vname, vtype, ftype, cap, odo, status in vehicles_data:
    v, _ = Vehicle.objects.get_or_create(
        vehicle_number=vnum,
        defaults={
            'vehicle_name': vname,
            'vehicle_type': vtype,
            'manufacturer': 'Caterpillar Inc.',
            'model': vname.split()[1],
            'fuel_type': ftype,
            'tank_capacity': cap,
            'odometer': odo,
            'status': status
        }
    )
    vehicle_objs.append(v)

# 5. Fuel Entries (Past 14 days)
today = timezone.now().date()
if FuelEntry.objects.count() < 10:
    for i in range(12, -1, -1):
        fdate = today - timedelta(days=i)
        v = random.choice(vehicle_objs)
        drv = random.choice(driver_objs)
        rate_obj = rate_objs[v.fuel_type]
        qty = round(random.uniform(80.0, float(v.tank_capacity) * 0.8), 2)
        v.odometer += random.randint(120, 350)
        v.save()

        FuelEntry.objects.create(
            vehicle=v,
            driver=drv,
            fuel_rate=rate_obj,
            fuel_type=v.fuel_type,
            quantity_liters=qty,
            price_per_liter=rate_obj.price_per_liter,
            total_amount=round(qty * float(rate_obj.price_per_liter), 2),
            odometer_reading=v.odometer,
            date=fdate
        )

print("Sample Caterpillar fleet data seeded successfully!")
