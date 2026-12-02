
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, MaxLengthValidator, RegexValidator
from django.utils import timezone
from django.core.exceptions import ValidationError


# Create your models here.

class Specialty(models.Model):
    name = models.CharField(max_length=255)

    class Meta:
        verbose_name = "Specialty"
        verbose_name_plural = "Specialties"

    def __str__(self):
        return self.name


class User(AbstractUser):
    pass


phone_validator = RegexValidator(
    r'^\d{8}$',
    message='Le numéro de téléphone doit contenir exactement 8 chiffres.'
)


class Doctor(User):
    license_number = models.CharField(
        max_length=6,
        unique=True,
        validators=[MinLengthValidator(6), MaxLengthValidator(6)]
    )

    phone = models.CharField(max_length=8, validators=[phone_validator])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    specialties = models.ManyToManyField(
        Specialty,
        related_name='doctors',
    )

    class Meta:
        verbose_name = "Doctor"
        verbose_name_plural = "Doctors"

    def __str__(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username


national_id_validator = RegexValidator(
    r'^\d{8}$',
    message='Le numéro CIN doit contenir exactement 8 chiffres.'
)


def validate_past_date(value):
    if value >= timezone.localdate():
        raise ValidationError(
            "La date de naissance doit être antérieure à aujourd'hui."
        )


class Patient(User):
    national_id = models.CharField(
        max_length=8,
        unique=True,
        validators=[national_id_validator]
    )

    phone = models.CharField(
        max_length=8,
        validators=[phone_validator]
    )
    birth_date = models.DateField(validators=[validate_past_date])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Patient"
        verbose_name_plural = "Patients"

    def __str__(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

