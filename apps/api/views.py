from rest_framework import generics, permissions
from apps.vehicles.models import Vehicle
from apps.fuel.models import FuelEntry
from .serializers import VehicleSerializer, FuelEntrySerializer

class VehicleListAPIView(generics.ListAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class VehicleCreateAPIView(generics.CreateAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer
    permission_classes = [permissions.IsAuthenticated]

class FuelEntryListAPIView(generics.ListAPIView):
    queryset = FuelEntry.objects.select_related('vehicle', 'driver').all().order_by('-date')
    serializer_class = FuelEntrySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class FuelEntryCreateAPIView(generics.CreateAPIView):
    queryset = FuelEntry.objects.all()
    serializer_class = FuelEntrySerializer
    permission_classes = [permissions.IsAuthenticated]
