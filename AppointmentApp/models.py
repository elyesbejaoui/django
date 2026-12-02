
from django.db import models
from AccountApp.models import Doctor, Patient
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.urls import reverse

# Create your models here.

class Appointment(models.Model):
    reason = models.TextField()

    prescription = models.FileField(
        blank=True,
        upload_to='prescriptions/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
    )

    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        CONFIRMED = "CONFIRMED", "Confirmé"
        CANCELLED = "CANCELLED", "Annulé"

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING
    )

    duration_minutes = models.PositiveIntegerField(default=30)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    appointment_date = models.DateTimeField()

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='appointments'
    )

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='appointments'
    )

    def clean(self):
        super().clean()
        if self._state.adding:
            date_changed = True
        else:
            original_date = type(self).objects.filter(pk=self.pk).values_list(
                'appointment_date',
                flat=True,
            ).first()
            date_changed = original_date != self.appointment_date

        if (
            date_changed
            and self.appointment_date is not None
            and self.appointment_date <= timezone.now()
        ):
            raise ValidationError({
                'appointment_date': (
                    "La date du rendez-vous doit être postérieure à maintenant."
                )
            })

    class Meta:
        ordering = ('appointment_date',)
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unicite_patient-doctor-date',
                violation_error_message=(
                    "Ce médecin a déjà un rendez-vous à cette date."
                ),
            )
        ]

    def __str__(self):
        return (
            f"{self.patient} - {self.doctor} "
            f"({self.appointment_date:%d/%m/%Y %H:%M})"
        )

    def get_absolute_url(self):
        return reverse('appointment_detail', kwargs={'pk': self.pk})

