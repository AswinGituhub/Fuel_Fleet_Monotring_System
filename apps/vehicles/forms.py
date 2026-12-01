from django import forms
from .models import Vehicle

class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = [
            'vehicle_number',
            'vehicle_name',
            'vehicle_type',
            'manufacturer',
            'model',
            'fuel_type',
            'tank_capacity',
            'odometer',
            'status',
        ]
        widgets = {
            'vehicle_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. CAT-EX-001'}),
            'vehicle_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Heavy Excavator 330D'}),
            'vehicle_type': forms.Select(attrs={'class': 'form-select'}),
            'manufacturer': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Caterpillar'}),
            'model': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 330D L'}),
            'fuel_type': forms.Select(attrs={'class': 'form-select'}),
            'tank_capacity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'e.g. 520.00'}),
            'odometer': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 12500'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }