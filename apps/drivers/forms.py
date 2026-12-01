from django import forms
from .models import Driver

class DriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = [
            'employee_id',
            'driver_name',
            'license_number',
            'phone',
            'address',
            'joining_date',
            'status',
        ]
        widgets = {
            'employee_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. EMP-101'}),
            'driver_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'license_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'License No.'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Address'}),
            'joining_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }