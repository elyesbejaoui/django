from rest_framework import viewsets
from rest_framework.permissions import DjangoModelPermissions

from AccountApp.models import Doctor, Patient, Specialty
from AccountApp.serializers import (
    DoctorSerializer,
    PatientSerializer,
    SpecialtySerializer,
)
from AppointmentApp.models import Appointment
from AppointmentApp.serializers import AppointmentSerializer


class SpecialtyViewSet(viewsets.ModelViewSet):
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
    permission_classes = (DjangoModelPermissions,)


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.prefetch_related('specialties')
    serializer_class = DoctorSerializer
    permission_classes = (DjangoModelPermissions,)


class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = (DjangoModelPermissions,)


class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.select_related('doctor', 'patient')
    serializer_class = AppointmentSerializer
    permission_classes = (DjangoModelPermissions,)
