from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.auth.models import User
from apps.vehicles.models import Vehicle
from apps.drivers.models import Driver

class FuelRate(models.Model):
    FUEL_TYPES = [
        ("Diesel", "Diesel"),
        ("Petrol", "Petrol"),
        ("CNG", "CNG"),
    ]
    fuel_type = models.CharField(
        max_length=20,
        choices=FUEL_TYPES
    )
    price_per_liter = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='fuel_rates_updated')
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.price_per_liter is not None and self.price_per_liter <= 0:
            raise ValidationError({'price_per_liter': 'Price per liter must be greater than 0.'})

    def __str__(self):
        return f"{self.fuel_type} - ₹{self.price_per_liter}/L ({self.updated_at.strftime('%Y-%m-%d') if self.updated_at else ''})"

class FuelEntry(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='fuel_entries')
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, blank=True, related_name='fuel_entries')
    fuel_rate = models.ForeignKey(FuelRate, on_delete=models.SET_NULL, null=True, blank=True, related_name='fuel_entries')
    
    fuel_type = models.CharField(max_length=20, choices=Vehicle.FUEL_TYPES, default='Diesel')
    quantity_liters = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    price_per_liter = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, blank=True, null=True)
    odometer_reading = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    calculated_mileage = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(default=timezone.now)

    def clean(self):
        if self.quantity_liters is not None and self.quantity_liters <= 0:
            raise ValidationError({'quantity_liters': 'Quantity must be greater than 0.'})
        if self.price_per_liter is not None and self.price_per_liter <= 0:
            raise ValidationError({'price_per_liter': 'Price per liter must be greater than 0.'})
        if self.odometer_reading is not None and self.odometer_reading < 0:
            raise ValidationError({'odometer_reading': 'Odometer reading cannot be negative.'})

    def save(self, *args, **kwargs):
        self.clean()
        if self.quantity_liters and self.price_per_liter:
            self.total_amount = self.quantity_liters * self.price_per_liter
        super().save(*args, **kwargs)

        # Update vehicle odometer if reading is higher
        if self.vehicle and self.odometer_reading:
            if self.odometer_reading > self.vehicle.odometer:
                self.vehicle.odometer = int(self.odometer_reading)
                self.vehicle.save(update_fields=['odometer'])

    @property
    def total_cost(self):
        return self.total_amount or 0

    @property
    def liters(self):
        return self.quantity_liters or 0

    def __str__(self):
        return f"{self.vehicle.vehicle_number} - {self.quantity_liters}L on {self.date}"