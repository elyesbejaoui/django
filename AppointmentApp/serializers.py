from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = (
            'id',
            'doctor',
            'patient',
            'appointment_date',
            'duration_minutes',
            'reason',
            'prescription',
            'status',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    def validate(self, attrs):
        appointment = self.instance or Appointment()
        for field, value in attrs.items():
            setattr(appointment, field, value)
        try:
            appointment.full_clean()
        except DjangoValidationError as exc:
            if hasattr(exc, 'message_dict'):
                raise serializers.ValidationError(exc.message_dict) from exc
            raise serializers.ValidationError(exc.messages) from exc
        return attrs

    def create(self, validated_data):
        validated_data['status'] = Appointment.Status.PENDING
        return super().create(validated_data)
