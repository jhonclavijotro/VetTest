from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from users.models import User, ClinicProfile
from patients.models import Patient
from lab.models import TestCatalog, ServiceOrder, TestOrder

class Command(BaseCommand):
    help = 'Puebla la base de datos con datos de prueba iniciales para desarrollo y validacion.'

    def handle(self, *args, **options):
        self.stdout.write('Iniciando poblamiento de base de datos...')

        # 1. Crear Usuarios de Prueba
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@vetlab.com',
                'role': User.Roles.ADMIN
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Usuario Administrador creado: admin / admin123'))

        clinic_user, created = User.objects.get_or_create(
            username='clinica_norte',
            defaults={
                'email': 'norte@veterinaria.com',
                'role': User.Roles.CLINIC
            }
        )
        if created:
            clinic_user.set_password('clinica123')
            clinic_user.save()
            self.stdout.write(self.style.SUCCESS('Usuario Clinica creado: clinica_norte / clinica123'))

        clinic_profile, _ = ClinicProfile.objects.get_or_create(
            user=clinic_user,
            defaults={
                'name': 'Clínica Veterinaria Norte',
                'phone': '555-0199',
                'address': 'Av. Principal Norte #123'
            }
        )

        owner_user, created = User.objects.get_or_create(
            username='propietario',
            defaults={
                'email': 'juan@gmail.com',
                'role': User.Roles.OWNER
            }
        )
        if created:
            owner_user.set_password('owner123')
            owner_user.save()
            self.stdout.write(self.style.SUCCESS('Usuario Propietario creado: propietario / owner123'))

        # 2. Crear Catalogo de Examenes
        tests_data = [
            {'name': 'Hemograma Completo', 'code': 'HEMO', 'price': Decimal('45.50'), 'estimated_hours': 12},
            {'name': 'Perfil Bioquímico (12 Parámetros)', 'code': 'BIOQ', 'price': Decimal('80.00'), 'estimated_hours': 24},
            {'name': 'Coprológico General', 'code': 'COPR', 'price': Decimal('25.00'), 'estimated_hours': 8},
            {'name': 'Uroanálisis Clínico', 'code': 'URO', 'price': Decimal('30.00'), 'estimated_hours': 6},
            {'name': 'Descarte de Leucemia Felina (ViLEF)', 'code': 'VILEF', 'price': Decimal('60.00'), 'estimated_hours': 12},
        ]

        catalogs = {}
        for test_item in tests_data:
            catalog, created_cat = TestCatalog.objects.get_or_create(
                code=test_item['code'],
                defaults={
                    'name': test_item['name'],
                    'price': test_item['price'],
                    'estimated_hours': test_item['estimated_hours']
                }
            )
            catalogs[test_item['code']] = catalog
            if created_cat:
                self.stdout.write(f"Examen creado: {catalog.name} ({catalog.code})")

        # 3. Crear Mascotas (Pacientes)
        pet1, created_p1 = Patient.objects.get_or_create(
            name='Max',
            created_by=clinic_profile,
            defaults={
                'species': Patient.Species.CANINE,
                'breed': 'Golden Retriever',
                'sex': Patient.Sexes.MALE,
                'birth_date': timezone.now().date() - timezone.timedelta(days=365*3), # 3 años
                'owner_name': 'Juan Pérez',
                'owner_phone': '555-9876',
                'owner_email': 'juan@gmail.com'
            }
        )
        if created_p1:
            self.stdout.write(f"Mascota registrada: {pet1.name}")

        pet2, created_p2 = Patient.objects.get_or_create(
            name='Luna',
            created_by=clinic_profile,
            defaults={
                'species': Patient.Species.FELINE,
                'breed': 'Siamés',
                'sex': Patient.Sexes.FEMALE,
                'birth_date': timezone.now().date() - timezone.timedelta(days=365), # 1 año
                'owner_name': 'María Gómez',
                'owner_phone': '555-4321',
                'owner_email': 'maria@gmail.com'
            }
        )
        if created_p2:
            self.stdout.write(f"Mascota registrada: {pet2.name}")

        # 4. Crear Órdenes de Servicio e Historial
        # Orden 1: Completada con resultado fake
        order1, created_o1 = ServiceOrder.objects.get_or_create(
            order_number='ORD-001-MAX',
            defaults={
                'patient': pet1,
                'clinic': clinic_profile,
                'paid': True,
                'status': 'COMPLETED'
            }
        )
        if created_o1:
            # Crear los TestOrder asociados
            t1 = TestOrder.objects.create(
                service_order=order1,
                test_catalog=catalogs['HEMO'],
                status=TestOrder.TestStatus.COMPLETED,
                completed_at=timezone.now() - timezone.timedelta(days=2),
                result_notes="Valores normales en rango de referencia."
            )
            # Simular archivo PDF de resultados
            from django.core.files.base import ContentFile
            t1.result_file.save('resultado_hemo_max.pdf', ContentFile(b'PDF clinico simulado'))
            t1.save()

            TestOrder.objects.create(
                service_order=order1,
                test_catalog=catalogs['COPR'],
                status=TestOrder.TestStatus.COMPLETED,
                completed_at=timezone.now() - timezone.timedelta(days=2),
                result_notes="Muestra coprologica negativa a parásitos."
            )
            order1.refresh_from_db()
            self.stdout.write(f"Orden Completada creada: {order1.order_number}")

        # Orden 2: En Proceso
        order2, created_o2 = ServiceOrder.objects.get_or_create(
            order_number='ORD-002-LUNA',
            defaults={
                'patient': pet2,
                'clinic': clinic_profile,
                'paid': False,
                'status': 'PROCESSING'
            }
        )
        if created_o2:
            TestOrder.objects.create(
                service_order=order2,
                test_catalog=catalogs['VILEF'],
                status=TestOrder.TestStatus.PROCESSING
            )
            order2.refresh_from_db()
            self.stdout.write(f"Orden En Proceso creada: {order2.order_number}")

        # Orden 3: Pendiente (Nueva)
        order3, created_o3 = ServiceOrder.objects.get_or_create(
            order_number='ORD-003-MAX',
            defaults={
                'patient': pet1,
                'clinic': clinic_profile,
                'paid': False,
                'status': 'PENDING'
            }
        )
        if created_o3:
            TestOrder.objects.create(
                service_order=order3,
                test_catalog=catalogs['BIOQ'],
                status=TestOrder.TestStatus.PENDING
            )
            order3.refresh_from_db()
            self.stdout.write(f"Orden Pendiente creada: {order3.order_number}")

        self.style.SUCCESS('Poblamiento de base de datos finalizado exitosamente.')
