# Generated manually

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Vehicle',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                (
                    'vehicle_number',
                    models.CharField(max_length=20, unique=True),
                ),
                (
                    'vehicle_name',
                    models.CharField(max_length=100),
                ),
                (
                    'vehicle_type',
                    models.CharField(
                        max_length=50,
                        choices=[
                            ('Excavator', 'Excavator'),
                            ('Bulldozer', 'Bulldozer'),
                            ('Loader', 'Loader'),
                            ('Grader', 'Grader'),
                            ('Dump Truck', 'Dump Truck'),
                        ],
                    ),
                ),
                (
                    'fuel_type',
                    models.CharField(
                        max_length=20,
                        default='Diesel',
                    ),
                ),
                (
                    'tank_capacity',
                    models.DecimalField(
                        max_digits=8,
                        decimal_places=2,
                    ),
                ),
                (
                    'status',
                    models.CharField(
                        max_length=20,
                        default='Active',
                        choices=[
                            ('Active', 'Active'),
                            ('Maintenance', 'Maintenance'),
                            ('Inactive', 'Inactive'),
                        ],
                    ),
                ),
                (
                    'created_at',
                    models.DateTimeField(auto_now_add=True),
                ),
            ],
        ),
    ]