from django.db import models

class Vehicle(models.Model):

    VEHICLE_TYPES = [
        ('Excavator', 'Excavator'),
        ('Bulldozer', 'Bulldozer'),
        ('Loader', 'Loader'),
        ('Grader', 'Grader'),
        ('Dump Truck', 'Dump Truck'),
        ('Hauler', 'Hauler'),
        ('Other', 'Other'),
    ]

    FUEL_TYPES = [
        ('Diesel', 'Diesel'),
        ('Petrol', 'Petrol'),
        ('CNG', 'CNG'),
        ('Electric', 'Electric'),
    ]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Maintenance', 'Maintenance'),
        ('Inactive', 'Inactive'),
    ]

    vehicle_number = models.CharField(
        max_length=20,
        unique=True
    )

    vehicle_name = models.CharField(
        max_length=100
    )

    vehicle_type = models.CharField(
        max_length=50,
        choices=VEHICLE_TYPES,
        default='Dump Truck'
    )

    manufacturer = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )

    model = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )

    fuel_type = models.CharField(
        max_length=20,
        choices=FUEL_TYPES,
        default='Diesel'
    )

    tank_capacity = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=100.00
    )

    odometer = models.PositiveIntegerField(
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Active'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.vehicle_number} - {self.vehicle_name} ({self.vehicle_type})"