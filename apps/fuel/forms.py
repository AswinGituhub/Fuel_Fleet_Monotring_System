from django import forms
from .models import FuelEntry, FuelRate
from apps.vehicles.models import Vehicle
from apps.drivers.models import Driver

class FuelRateForm(forms.ModelForm):
    class Meta:
        model = FuelRate
        fields = ['fuel_type', 'price_per_liter']
        widgets = {
            'fuel_type': forms.Select(attrs={'class': 'form-select'}),
            'price_per_liter': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

class FuelEntryForm(forms.ModelForm):
    class Meta:
        model = FuelEntry
        fields = [
            'vehicle',
            'driver',
            'fuel_rate',
            'fuel_type',
            'quantity_liters',
            'price_per_liter',
            'odometer_reading',
            'date',
        ]
        widgets = {
            'vehicle': forms.Select(attrs={'class': 'form-select', 'id': 'id_vehicle'}),
            'driver': forms.Select(attrs={'class': 'form-select'}),
            'fuel_rate': forms.Select(attrs={'class': 'form-select', 'id': 'id_fuel_rate'}),
            'fuel_type': forms.Select(attrs={'class': 'form-select', 'id': 'id_fuel_type'}),
            'quantity_liters': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'id': 'id_quantity_liters'}),
            'price_per_liter': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'id': 'id_price_per_liter'}),
            'odometer_reading': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'id': 'id_odometer_reading'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        quantity = cleaned_data.get('quantity_liters')
        price = cleaned_data.get('price_per_liter')
        odometer = cleaned_data.get('odometer_reading')

        if quantity is not None and quantity <= 0:
            self.add_error('quantity_liters', 'Fuel quantity must be greater than 0.')

        if price is not None and price <= 0:
            self.add_error('price_per_liter', 'Price per liter must be greater than 0.')

        if odometer is not None and odometer < 0:
            self.add_error('odometer_reading', 'Odometer reading cannot be negative.')

        return cleaned_data