from rest_framework import serializers
from apps.vehicles.models import Vehicle
from apps.drivers.models import Driver
from apps.fuel.models import FuelRate, FuelEntry

class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = '__all__'

class DriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = '__all__'

class FuelRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FuelRate
        fields = '__all__'

class FuelEntrySerializer(serializers.ModelSerializer):
    vehicle_number = serializers.CharField(source='vehicle.vehicle_number', read_only=True)
    driver_name = serializers.CharField(source='driver.driver_name', read_only=True)

    class Meta:
        model = FuelEntry
        fields = '__all__'
