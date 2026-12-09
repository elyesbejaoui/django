from datetime import date

from django.contrib.auth import get_user_model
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
        self.user = get_user_model().objects.create_user(
            username='account-test-user',
            password='test-password',
        )
        self.client.force_login(self.user)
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

    def test_patient_list_shows_patient_fields_and_appointments_link(self):
        patient = Patient.objects.create(
            username='grace',
            first_name='Grace',
            last_name='Hopper',
            national_id='87654321',
            phone='12345678',
            birth_date=date(1990, 1, 1),
        )

        response = self.client.get(reverse('liste_patients'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'grace')
        self.assertContains(response, '87654321')
        self.assertContains(response, '12345678')
        self.assertContains(
            response,
            reverse('mes_rdv', kwargs={'patient_id': patient.pk}),
        )

    def test_specialty_detail_shows_associated_doctors(self):
        response = self.client.get(
            reverse(
                'detail_specialite',
                kwargs={'pk': self.specialty.pk},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Cardiologie')
        self.assertContains(response, 'Ada Lovelace')

    def test_create_specialty_saves_and_redirects_to_list(self):
        response = self.client.post(
            reverse('creer_specialite'),
            {'name': 'Dermatologie'},
        )

        self.assertRedirects(response, reverse('listeSpecialites'))
        self.assertTrue(
            Specialty.objects.filter(name='Dermatologie').exists()
        )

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

    def test_login_and_logout_routes(self):
        self.client.logout()
        login_url = reverse('login')
        logout_url = reverse('logout')

        login_page = self.client.get(login_url)
        self.assertEqual(login_page.status_code, 200)
        self.assertNotContains(login_page, '<nav')
        self.assertEqual(self.client.get(logout_url).status_code, 405)

        response = self.client.post(
            login_url,
            {
                'username': self.user.username,
                'password': 'test-password',
            },
        )
        self.assertRedirects(response, reverse('liste_patients'))
        patients_page = self.client.get(reverse('liste_patients'))
        self.assertContains(patients_page, 'Déconnexion')
        self.assertContains(patients_page, 'Médecins')

        response = self.client.post(logout_url)
        self.assertRedirects(response, login_url)

    def test_account_pages_redirect_anonymous_users_to_login(self):
        self.client.logout()
        protected_url = reverse('list_medecins')

        response = self.client.get(protected_url)

        self.assertRedirects(
            response,
            f'{reverse("login")}?next={protected_url}',
        )
