from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from AccountApp.models import Doctor, Patient

from .models import Appointment


class AppointmentModelTests(TestCase):
    def setUp(self):
        self.doctor = Doctor.objects.create(
            username='doctor',
            license_number='123456',
            phone='12345678',
        )
        self.patient = Patient.objects.create(
            username='patient',
            national_id='12345678',
            phone='87654321',
            birth_date=date(1990, 1, 1),
        )

    def test_new_appointment_cannot_be_in_the_past(self):
        appointment = Appointment(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() - timedelta(days=1),
            reason='Consultation',
        )

        with self.assertRaises(ValidationError) as error:
            appointment.full_clean()

        self.assertIn('appointment_date', error.exception.message_dict)

    def test_missing_appointment_date_returns_a_validation_error(self):
        appointment = Appointment(
            doctor=self.doctor,
            patient=self.patient,
            reason='Consultation',
        )

        with self.assertRaises(ValidationError) as error:
            appointment.full_clean()

        self.assertIn('appointment_date', error.exception.message_dict)

    def test_past_appointment_can_be_edited_without_changing_its_date(self):
        appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() - timedelta(days=1),
            reason='Consultation',
        )
        appointment.reason = 'Consultation terminée'

        appointment.full_clean()

        self.assertEqual(appointment.reason, 'Consultation terminée')


class AppointmentWorkflowTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username='appointment-test-user',
            password='test-password',
        )
        self.client.force_login(user)
        self.doctor = Doctor.objects.create(
            username='doctor',
            first_name='Ada',
            last_name='Lovelace',
            license_number='123456',
            phone='12345678',
        )
        self.patient = Patient.objects.create(
            username='patient',
            first_name='Grace',
            last_name='Hopper',
            national_id='12345678',
            phone='87654321',
            birth_date=date(1990, 1, 1),
        )

    def test_appointment_pages_redirect_anonymous_users_to_login(self):
        self.client.logout()
        protected_url = reverse('liste_rdv')

        response = self.client.get(protected_url)

        self.assertRedirects(
            response,
            f'{reverse("login")}?next={protected_url}',
        )

    def create_appointment(self, status=Appointment.Status.PENDING):
        appointment_date = (
            timezone.now()
            + timedelta(days=2, minutes=Appointment.objects.count())
        ).replace(second=0, microsecond=0)
        return Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=appointment_date,
            reason='Consultation',
            status=status,
        )

    def test_patient_can_create_appointment_and_status_starts_pending(self):
        appointment_date = timezone.localtime(
            timezone.now() + timedelta(days=3)
        ).replace(second=0, microsecond=0)
        response = self.client.post(
            reverse('prendre_rdv', kwargs={'patient_id': self.patient.pk}),
            {
                'doctor': self.doctor.pk,
                'appointment_date': appointment_date.strftime('%Y-%m-%dT%H:%M'),
                'reason': 'Consultation',
                'status': Appointment.Status.CONFIRMED,
            },
        )

        appointment = Appointment.objects.get()
        self.assertRedirects(
            response,
            reverse('mes_rdv', kwargs={'patient_id': self.patient.pk}),
        )
        self.assertEqual(appointment.patient, self.patient)
        self.assertEqual(appointment.status, Appointment.Status.PENDING)

    def test_patient_appointments_table_shows_case_study_fields(self):
        appointment = self.create_appointment()
        response = self.client.get(
            reverse('mes_rdv', kwargs={'patient_id': self.patient.pk})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, str(appointment.pk))
        self.assertContains(response, 'Consultation')
        self.assertContains(response, '30 min')
        self.assertContains(response, 'En attente')
        self.assertContains(
            response,
            reverse(
                'update_rdv',
                kwargs={
                    'patient_id': self.patient.pk,
                    'rdv_id': appointment.pk,
                },
            ),
        )
        self.assertContains(
            response,
            reverse(
                'delete_rdv',
                kwargs={
                    'patient_id': self.patient.pk,
                    'rdv_id': appointment.pk,
                },
            ),
        )

    def test_appointment_list_shows_delete_action(self):
        appointment = self.create_appointment()
        response = self.client.get(reverse('liste_rdv'))
        delete_url = reverse(
            'delete_rdv',
            kwargs={
                'patient_id': self.patient.pk,
                'rdv_id': appointment.pk,
            },
        )

        self.assertContains(response, f'href="{delete_url}"')
        self.assertContains(response, '>Supprimer</a>')

    def test_cancel_changes_status_and_rejects_non_post_requests(self):
        appointment = self.create_appointment()
        url = reverse(
            'annuler_rdv',
            kwargs={'patient_id': self.patient.pk, 'rdv_id': appointment.pk},
        )
        list_url = reverse('mes_rdv', kwargs={'patient_id': self.patient.pk})
        self.assertNotContains(self.client.get(list_url), 'disabled')

        response = self.client.get(url)
        self.assertEqual(response.status_code, 405)

        response = self.client.post(url)

        self.assertRedirects(
            response,
            reverse('mes_rdv', kwargs={'patient_id': self.patient.pk}),
        )
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.Status.CANCELLED)
        self.assertContains(self.client.get(list_url), 'disabled')

    def test_update_is_limited_to_pending_appointments(self):
        appointment = self.create_appointment()
        new_date = timezone.localtime(
            timezone.now() + timedelta(days=4)
        ).replace(second=0, microsecond=0)
        response = self.client.post(
            reverse(
                'update_rdv',
                kwargs={'patient_id': self.patient.pk, 'rdv_id': appointment.pk},
            ),
            {
                'appointment_date': new_date.strftime('%Y-%m-%dT%H:%M'),
                'reason': 'Nouveau motif',
                'status': Appointment.Status.CANCELLED,
            },
        )

        self.assertRedirects(
            response,
            reverse('mes_rdv', kwargs={'patient_id': self.patient.pk}),
        )
        appointment.refresh_from_db()
        self.assertEqual(appointment.reason, 'Nouveau motif')
        self.assertEqual(appointment.status, Appointment.Status.PENDING)

        appointment.status = Appointment.Status.CONFIRMED
        appointment.save(update_fields=('status',))
        response = self.client.get(
            reverse(
                'update_rdv',
                kwargs={'patient_id': self.patient.pk, 'rdv_id': appointment.pk},
            )
        )
        self.assertEqual(response.status_code, 404)

    def test_detail_view_cannot_show_another_patients_appointment(self):
        appointment = self.create_appointment()
        other_patient = Patient.objects.create(
            username='other_patient',
            national_id='23456789',
            phone='23456789',
            birth_date=date(1991, 1, 1),
        )
        response = self.client.get(
            reverse(
                'detail_rdv',
                kwargs={
                    'patient_id': other_patient.pk,
                    'rdv_id': appointment.pk,
                },
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_delete_redirects_to_patient_appointments(self):
        appointment = self.create_appointment()
        url = reverse(
            'delete_rdv',
            kwargs={'patient_id': self.patient.pk, 'rdv_id': appointment.pk},
        )

        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url)

        self.assertRedirects(
            response,
            reverse('mes_rdv', kwargs={'patient_id': self.patient.pk}),
        )
        self.assertFalse(Appointment.objects.filter(pk=appointment.pk).exists())

    def test_status_route_lists_only_matching_appointments(self):
        pending = self.create_appointment()
        confirmed = self.create_appointment(Appointment.Status.CONFIRMED)

        response = self.client.get(
            reverse('liste_rdv_par_statut', kwargs={'status': 'confirme'})
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['rendez_vous']), [confirmed])
        self.assertNotIn(pending, response.context['rendez_vous'])


class AppointmentAPITests(TestCase):
    def setUp(self):
        self.doctor = Doctor.objects.create(
            username='doctor',
            license_number='123456',
            phone='12345678',
        )
        self.patient = Patient.objects.create(
            username='patient',
            national_id='12345678',
            phone='87654321',
            birth_date=date(1990, 1, 1),
        )
        self.user = get_user_model().objects.create_user(
            username='secretary',
            password='strong-test-password',
            is_staff=True,
        )
        content_type = ContentType.objects.get_for_model(Appointment)
        self.user.user_permissions.add(
            Permission.objects.get(
                content_type=content_type,
                codename='view_appointment',
            ),
            Permission.objects.get(
                content_type=content_type,
                codename='add_appointment',
            ),
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_appointment_api_requires_authentication(self):
        response = APIClient().get('/api/appointments/')

        self.assertEqual(response.status_code, 403)

    def test_api_creation_uses_pending_status_and_checks_appointment_date(self):
        appointment_date = timezone.now() + timedelta(days=3)
        response = self.client.post(
            '/api/appointments/',
            {
                'doctor': self.doctor.pk,
                'patient': self.patient.pk,
                'appointment_date': appointment_date.isoformat(),
                'reason': 'Consultation',
                'status': Appointment.Status.CONFIRMED,
            },
            format='json',
        )

        self.assertEqual(response.status_code, 201, response.data)
        appointment = Appointment.objects.get()
        self.assertEqual(appointment.status, Appointment.Status.PENDING)

        response = self.client.post(
            '/api/appointments/',
            {
                'doctor': self.doctor.pk,
                'patient': self.patient.pk,
                'appointment_date': (
                    timezone.now() - timedelta(days=1)
                ).isoformat(),
                'reason': 'Rendez-vous passé',
            },
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('appointment_date', response.data)
