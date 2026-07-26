from django.test import TestCase
from django.urls import reverse
from users.models import User, ClinicProfile
from patients.models import Patient
# Import users.tests to trigger the runtime Python 3.14 Context copy patch
import users.tests

class PatientsViewsTestCase(TestCase):
    def setUp(self):
        # Clinic 1 setup
        self.clinic_user_1 = User.objects.create_user(
            username='clinic_1',
            password='password123',
            role=User.Roles.CLINIC
        )
        self.clinic_profile_1 = ClinicProfile.objects.create(
            user=self.clinic_user_1,
            name="Clínica Veterinaria Norte"
        )
        
        # Clinic 2 setup
        self.clinic_user_2 = User.objects.create_user(
            username='clinic_2',
            password='password123',
            role=User.Roles.CLINIC
        )
        self.clinic_profile_2 = ClinicProfile.objects.create(
            user=self.clinic_user_2,
            name="Clínica Veterinaria Sur"
        )

        # Owner User (non-clinic role)
        self.owner_user = User.objects.create_user(
            username='owner_user',
            password='password123',
            role=User.Roles.OWNER
        )

        # Register patient for Clinic 1
        self.patient_1 = Patient.objects.create(
            name="Max",
            species=Patient.Species.CANINE,
            breed="Labrador",
            sex=Patient.Sexes.MALE,
            owner_name="Juan Pérez",
            created_by=self.clinic_profile_1
        )
        
        # Register patient for Clinic 2
        self.patient_2 = Patient.objects.create(
            name="Luna",
            species=Patient.Species.FELINE,
            breed="Siames",
            sex=Patient.Sexes.FEMALE,
            owner_name="Maria Gomez",
            created_by=self.clinic_profile_2
        )

    def test_list_view_requires_login(self):
        response = self.client.get(reverse('patients:list'))
        self.assertEqual(response.status_code, 302)

    def test_list_view_denies_non_clinic_role(self):
        self.client.login(username='owner_user', password='password123')
        response = self.client.get(reverse('patients:list'))
        self.assertEqual(response.status_code, 403)  # Forbidden

    def test_list_view_filters_by_active_clinic(self):
        self.client.login(username='clinic_1', password='password123')
        response = self.client.get(reverse('patients:list'))
        self.assertEqual(response.status_code, 200)
        
        # Verify only patients registered by Clinic 1 are shown
        patients_in_context = response.context['patients']
        self.assertEqual(len(patients_in_context), 1)
        self.assertEqual(patients_in_context[0].name, "Max")

    def test_create_view_requires_login(self):
        response = self.client.get(reverse('patients:create'))
        self.assertEqual(response.status_code, 302)

    def test_create_view_successful_post(self):
        self.client.login(username='clinic_1', password='password123')
        
        post_data = {
            'name': 'Rocky',
            'species': Patient.Species.CANINE,
            'breed': 'Boxer',
            'sex': Patient.Sexes.MALE,
            'owner_name': 'Pedro Diaz',
            'owner_phone': '1234567',
            'owner_email': 'pedro@email.com'
        }
        
        response = self.client.post(reverse('patients:create'), post_data)
        self.assertEqual(response.status_code, 302)  # Redirects to list on success
        
        # Verify Rocky was created and linked automatically to Clinic 1
        new_patient = Patient.objects.get(name='Rocky')
        self.assertEqual(new_patient.created_by, self.clinic_profile_1)

    def test_list_view_search_filter(self):
        self.client.login(username='clinic_1', password='password123')
        
        # Search by patient name
        response = self.client.get(reverse('patients:list'), {'q': 'Max'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['patients']), 1)
        self.assertEqual(response.context['patients'][0].name, "Max")

        # Search by breed
        response = self.client.get(reverse('patients:list'), {'q': 'Labrador'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['patients']), 1)

        # Search by owner name
        response = self.client.get(reverse('patients:list'), {'q': 'Juan'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['patients']), 1)

        # Non-matching query
        response = self.client.get(reverse('patients:list'), {'q': 'NonExistent'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['patients']), 0)

    def test_list_view_htmx_partial(self):
        self.client.login(username='clinic_1', password='password123')
        # Simulate HTMX request by passing the header
        response = self.client.get(reverse('patients:list'), HTTP_HX_REQUEST='true')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'patients/partials/patient_table_rows.html')
        self.assertTemplateNotUsed(response, 'patients/patient_list.html')

    def test_patient_detail_view_success(self):
        self.client.login(username='clinic_1', password='password123')
        response = self.client.get(reverse('patients:detail', kwargs={'pk': self.patient_1.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['patient'].name, "Max")
        self.assertIn('orders', response.context)

    def test_patient_detail_view_denied_other_clinic(self):
        # Clinic 2 trying to view Clinic 1's patient
        self.client.login(username='clinic_2', password='password123')
        response = self.client.get(reverse('patients:detail', kwargs={'pk': self.patient_1.pk}))
        self.assertEqual(response.status_code, 404) # Not found in Clinic 2's queryset

    def test_patient_detail_view_requires_clinic_role(self):
        self.client.login(username='owner_user', password='password123')
        response = self.client.get(reverse('patients:detail', kwargs={'pk': self.patient_1.pk}))
        self.assertEqual(response.status_code, 403)
