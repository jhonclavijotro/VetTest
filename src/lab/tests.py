from django.test import TestCase
from decimal import Decimal
from django.urls import reverse
from django.utils import timezone
from users.models import User, ClinicProfile
from patients.models import Patient
from lab.models import TestCatalog, ServiceOrder, TestOrder
# Import users.tests to trigger the runtime Python 3.14 Context copy patch
import users.tests

class LabWorkflowTestCase(TestCase):
    def setUp(self):
        # Create clinic client user and profile 1
        self.clinic_user = User.objects.create_user(
            username='vet_clinic',
            password='password123',
            role=User.Roles.CLINIC
        )
        self.clinic_profile = ClinicProfile.objects.create(
            user=self.clinic_user,
            name="Clínica Veterinaria San José",
            phone="1234567"
        )
        
        # Create clinic client user and profile 2
        self.clinic_user_2 = User.objects.create_user(
            username='vet_clinic_2',
            password='password123',
            role=User.Roles.CLINIC
        )
        self.clinic_profile_2 = ClinicProfile.objects.create(
            user=self.clinic_user_2,
            name="Clínica Veterinaria San Miguel",
            phone="9876543"
        )

        # Create patient for clinic 1
        self.patient = Patient.objects.create(
            name="Max",
            species=Patient.Species.CANINE,
            breed="Labrador",
            sex=Patient.Sexes.MALE,
            owner_name="Juan Pérez",
            created_by=self.clinic_profile
        )

        # Create patient for clinic 2
        self.patient_2 = Patient.objects.create(
            name="Luna",
            species=Patient.Species.FELINE,
            breed="Siames",
            sex=Patient.Sexes.FEMALE,
            owner_name="Maria Gomez",
            created_by=self.clinic_profile_2
        )
        
        # Create test types in catalog
        self.hemo_test = TestCatalog.objects.create(
            name="Hemograma Completo",
            code="HEMO",
            price=Decimal("45.50"),
            estimated_hours=12
        )
        self.bioq_test = TestCatalog.objects.create(
            name="Perfil Bioquímico",
            code="BIOQ",
            price=Decimal("80.00"),
            estimated_hours=24
        )
        # Create laboratory admin user
        self.admin_user = User.objects.create_user(
            username='admin_user',
            password='password123',
            role=User.Roles.ADMIN
        )

    def test_service_order_creation_and_qr(self):
        # Create service order
        order = ServiceOrder.objects.create(
            patient=self.patient,
            clinic=self.clinic_profile
        )
        
        # Verify unique order number is auto-generated
        self.assertTrue(order.order_number.startswith("ORD-"))
        self.assertEqual(order.total_amount, Decimal("0.00"))
        
        # Verify QR code image is generated and saved
        self.assertTrue(order.qr_code_image)
        self.assertTrue(order.qr_code_image.name.endswith("_qr.png"))

    def test_test_order_calculation(self):
        # Create service order
        order = ServiceOrder.objects.create(
            patient=self.patient,
            clinic=self.clinic_profile
        )
        
        # Add a test
        test_order_1 = TestOrder.objects.create(
            service_order=order,
            test_catalog=self.hemo_test
        )
        
        # Refresh order from DB to check recalculation
        order.refresh_from_db()
        self.assertEqual(order.total_amount, Decimal("45.50"))
        
        # Add another test
        test_order_2 = TestOrder.objects.create(
            service_order=order,
            test_catalog=self.bioq_test
        )
        
        # Refresh order from DB
        order.refresh_from_db()
        self.assertEqual(order.total_amount, Decimal("125.50"))

    def test_lab_worklist_rbac(self):
        # Admin can view worklist
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('lab:worklist'))
        self.assertEqual(response.status_code, 200)

        # Clinic client is forbidden
        self.client.force_login(self.clinic_user)
        response = self.client.get(reverse('lab:worklist'))
        self.assertEqual(response.status_code, 403)

    def test_update_test_status(self):
        # Create order and test
        order = ServiceOrder.objects.create(
            patient=self.patient,
            clinic=self.clinic_profile
        )
        test_order = TestOrder.objects.create(
            service_order=order,
            test_catalog=self.hemo_test,
            status=TestOrder.TestStatus.PENDING
        )
        
        self.client.force_login(self.admin_user)
        
        # Update status PENDING -> PROCESSING
        response = self.client.post(reverse('lab:update_test_status', kwargs={'pk': test_order.pk}))
        self.assertEqual(response.status_code, 200)
        test_order.refresh_from_db()
        self.assertEqual(test_order.status, TestOrder.TestStatus.PROCESSING)
        self.assertIn('X-Alert', response.headers)

        # Update status PROCESSING -> PENDING
        response = self.client.post(reverse('lab:update_test_status', kwargs={'pk': test_order.pk}))
        self.assertEqual(response.status_code, 200)
        test_order.refresh_from_db()
        self.assertEqual(test_order.status, TestOrder.TestStatus.PENDING)

    def test_upload_test_results(self):
        # Create order and test
        order = ServiceOrder.objects.create(
            patient=self.patient,
            clinic=self.clinic_profile
        )
        test_order = TestOrder.objects.create(
            service_order=order,
            test_catalog=self.hemo_test,
            status=TestOrder.TestStatus.PROCESSING
        )
        
        self.client.force_login(self.admin_user)
        
        # Mock file upload
        from django.core.files.uploadedfile import SimpleUploadedFile
        pdf_file = SimpleUploadedFile("results.pdf", b"pdf content", content_type="application/pdf")
        
        response = self.client.post(
            reverse('lab:upload_result', kwargs={'pk': test_order.pk}),
            data={'result_notes': 'Todo bien.', 'result_file': pdf_file}
        )
        self.assertEqual(response.status_code, 302) # redirects to worklist
        
        test_order.refresh_from_db()
        self.assertEqual(test_order.status, TestOrder.TestStatus.COMPLETED)
        self.assertEqual(test_order.result_notes, 'Todo bien.')
        self.assertTrue(test_order.result_file)

    # --- VIEW TESTS ---

    def test_order_list_requires_login(self):
        response = self.client.get(reverse('lab:order_list'))
        self.assertEqual(response.status_code, 302)

    def test_order_list_filters_by_clinic(self):
        # Create an order for clinic 1
        order_1 = ServiceOrder.objects.create(
            patient=self.patient,
            clinic=self.clinic_profile
        )
        # Create an order for clinic 2
        order_2 = ServiceOrder.objects.create(
            patient=self.patient_2,
            clinic=self.clinic_profile_2
        )

        self.client.login(username='vet_clinic', password='password123')
        response = self.client.get(reverse('lab:order_list'))
        self.assertEqual(response.status_code, 200)
        
        # Verify clinic 1 only lists its own orders
        orders_in_context = response.context['orders']
        self.assertEqual(len(orders_in_context), 1)
        self.assertEqual(orders_in_context[0].order_number, order_1.order_number)

    def test_order_create_view_post(self):
        self.client.login(username='vet_clinic', password='password123')
        
        post_data = {
            'patient': self.patient.id,
            'tests': [self.hemo_test.id, self.bioq_test.id]
        }
        
        response = self.client.post(reverse('lab:order_create'), post_data)
        # Redirect on successful post
        self.assertEqual(response.status_code, 302)
        
        # Verify ServiceOrder was created with matching sum and 2 children TestOrders
        order = ServiceOrder.objects.get(clinic=self.clinic_profile, patient=self.patient)
        self.assertEqual(order.tests.count(), 2)
        self.assertEqual(order.total_amount, Decimal("125.50"))

    def test_order_detail_view_security(self):
        # Create an order for clinic 2
        order_2 = ServiceOrder.objects.create(
            patient=self.patient_2,
            clinic=self.clinic_profile_2
        )

        # Login as clinic 1 and try to access clinic 2's details page
        self.client.login(username='vet_clinic', password='password123')
        response = self.client.get(reverse('lab:order_detail', kwargs={'order_number': order_2.order_number}))
        # Verify it raises a 404 to hide other clinics orders
        self.assertEqual(response.status_code, 404)
