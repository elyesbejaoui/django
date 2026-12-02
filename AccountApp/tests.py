from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Doctor, Patient, Specialty


class AccountModelTests(TestCase):
    def test_patient_birth_date_must_be_in_the_past(self):
        patient = Patient(
            username='patient',
            national_id='12345678',
            phone='12345678',
            birth_date=date.today(),
        )

        with self.assertRaises(ValidationError) as error:
            patient.full_clean()

        self.assertIn('birth_date', error.exception.message_dict)


class AccountViewTests(TestCase):
    def setUp(self):
        self.specialty = Specialty.objects.create(name='Cardiologie')
        self.doctor = Doctor.objects.create(
            username='doctor',
            first_name='Ada',
            last_name='Lovelace',
            license_number='123456',
            phone='12345678',
        )
        self.doctor.specialties.add(self.specialty)

    def test_doctor_list_uses_specialties_in_template(self):
        response = self.client.get(reverse('list_medecins'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ada Lovelace')
        self.assertContains(response, 'Cardiologie')

    def test_doctor_detail_returns_404_for_unknown_doctor(self):
        response = self.client.get(
            reverse('detail_medecin', kwargs={'pk': self.doctor.pk + 100})
        )

        self.assertEqual(response.status_code, 404)

    def test_bonjour_uses_the_class_from_the_url(self):
        response = self.client.get(
            reverse('bonjour', kwargs={'classe': 'Django'})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Bonjour Django')
