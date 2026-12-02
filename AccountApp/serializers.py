from django.db import transaction
from rest_framework import serializers

from .models import Doctor, Patient, Specialty


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = ('id', 'name')
        read_only_fields = ('id',)


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'license_number',
            'phone',
            'specialties',
        )
        read_only_fields = ('id',)

    @transaction.atomic
    def create(self, validated_data):
        specialties = validated_data.pop('specialties', [])
        doctor = Doctor(**validated_data)
        doctor.set_unusable_password()
        doctor.save()
        doctor.specialties.set(specialties)
        return doctor


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'national_id',
            'phone',
            'birth_date',
        )
        read_only_fields = ('id',)

    @transaction.atomic
    def create(self, validated_data):
        patient = Patient(**validated_data)
        patient.set_unusable_password()
        patient.save()
        return patient
