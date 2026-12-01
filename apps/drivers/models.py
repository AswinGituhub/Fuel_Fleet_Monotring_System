from django.db import models

class Driver(models.Model):

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    ]

    employee_id = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        null=True
    )

    driver_name = models.CharField(max_length=100)

    license_number = models.CharField(
        max_length=50,
        unique=True
    )

    phone = models.CharField(
        max_length=15
    )

    address = models.TextField(blank=True, default='')

    joining_date = models.DateField(blank=True, null=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Active'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        emp_str = f" ({self.employee_id})" if self.employee_id else ""
        return f"{self.driver_name}{emp_str}"