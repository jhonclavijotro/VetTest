import qrcode
from io import BytesIO
from django.db import models
from django.core.files import File
from django.utils import timezone
from patients.models import Patient
from users.models import ClinicProfile

class TestCatalog(models.Model):
    """
    Catalog of available clinical tests, prices, and turnaround times.
    """
    name = models.CharField(max_length=255, verbose_name="Nombre de la Prueba")
    code = models.CharField(max_length=50, unique=True, verbose_name="Código")
    description = models.TextField(blank=True, verbose_name="Descripción")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio")
    estimated_hours = models.PositiveIntegerField(default=24, verbose_name="Tiempo Estimado (Horas)")

    def __str__(self):
        return f"{self.name} ({self.code})"


class ServiceOrder(models.Model):
    """
    Represents a case order that clusters multiple clinical tests for a patient.
    """
    class OrderStatus(models.TextChoices):
        RECEIVED = 'RECEIVED', 'Ingresada'
        PROCESSING = 'PROCESSING', 'En Proceso'
        COMPLETED = 'COMPLETED', 'Lista/Finalizada'

    order_number = models.CharField(
        max_length=50,
        unique=True,
        editable=False,
        verbose_name="Número de Orden"
    )
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='service_orders',
        verbose_name="Paciente"
    )
    clinic = models.ForeignKey(
        ClinicProfile,
        on_delete=models.CASCADE,
        related_name='service_orders',
        verbose_name="Veterinaria Solicitante"
    )
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.RECEIVED,
        verbose_name="Estado de la Orden"
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        verbose_name="Monto Total"
    )
    paid = models.BooleanField(
        default=False,
        verbose_name="Pagado"
    )
    qr_code_image = models.ImageField(
        upload_to='qr_codes/',
        blank=True,
        null=True,
        verbose_name="Código QR"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def calculate_total(self):
        """
        Recalculates the total cost of all ordered tests.
        """
        total = self.tests.aggregate(models.Sum('test_catalog__price'))['test_catalog__price__sum']
        self.total_amount = total or 0.00
        self.save(update_fields=['total_amount'])

    def save(self, *args, **kwargs):
        # Generate custom unique order number if not set
        if not self.order_number:
            import uuid
            self.order_number = f"ORD-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"

        # Generate QR code containing tracking info
        if not self.qr_code_image:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            # Encode metadata for sample labeling
            qr_data = (
                f"Orden: {self.order_number}\n"
                f"Paciente: {self.patient.name}\n"
                f"Especie: {self.patient.get_species_display()}\n"
                f"Veterinaria: {self.clinic.name}"
            )
            qr.add_data(qr_data)
            qr.make(fit=True)

            img = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            
            # Save QR to storage
            self.qr_code_image.save(f"{self.order_number}_qr.png", File(buffer), save=False)

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_number} - {self.patient.name}"


class TestOrder(models.Model):
    """
    Represents an individual test ordered within a ServiceOrder.
    """
    class TestStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pendiente'
        PROCESSING = 'PROCESSING', 'En Proceso'
        COMPLETED = 'COMPLETED', 'Completado'

    service_order = models.ForeignKey(
        ServiceOrder,
        on_delete=models.CASCADE,
        related_name='tests',
        verbose_name="Orden de Servicio"
    )
    test_catalog = models.ForeignKey(
        TestCatalog,
        on_delete=models.PROTECT,
        related_name='test_orders',
        verbose_name="Prueba de Laboratorio"
    )
    status = models.CharField(
        max_length=20,
        choices=TestStatus.choices,
        default=TestStatus.PENDING,
        verbose_name="Estado de la Prueba"
    )
    result_notes = models.TextField(
        blank=True,
        verbose_name="Notas de Resultado"
    )
    result_file = models.FileField(
        upload_to='results/',
        blank=True,
        null=True,
        verbose_name="Resultado (PDF)"
    )
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="Fecha de Finalización"
    )

    def save(self, *args, **kwargs):
        # Automatically set completion timestamp when marked as COMPLETED
        if self.status == self.TestStatus.COMPLETED and not self.completed_at:
            self.completed_at = timezone.now()
        elif self.status != self.TestStatus.COMPLETED:
            self.completed_at = None

        super().save(*args, **kwargs)
        
        # Trigger total amount calculation on the parent order
        self.service_order.calculate_total()

    def __str__(self):
        return f"{self.service_order.order_number} - {self.test_catalog.name} ({self.get_status_display()})"
