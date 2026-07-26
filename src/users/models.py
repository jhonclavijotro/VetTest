from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    """
    Custom user model representing laboratory personnel, clinic clients,
    and patient owners.
    """
    class Roles(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrador del Laboratorio'
        CLINIC = 'CLINIC', 'Cliente (Veterinaria/Médico)'
        OWNER = 'OWNER', 'Responsable del Paciente (Dueño)'

    role = models.CharField(
        max_length=15,
        choices=Roles.choices,
        default=Roles.OWNER,
        help_text="Rol asignado al usuario para el control de acceso."
    )

    def is_admin(self):
        return self.role == self.Roles.ADMIN

    def is_clinic(self):
        return self.role == self.Roles.CLINIC

    def is_owner(self):
        return self.role == self.Roles.OWNER

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class ClinicProfile(models.Model):
    """
    Profile specific to clinics/veterinarians who order lab tests.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='clinic_profile',
        limit_choices_to={'role': User.Roles.CLINIC}
    )
    name = models.CharField(max_length=255, verbose_name="Nombre de la Veterinaria/Médico")
    phone = models.CharField(max_length=50, blank=True, verbose_name="Teléfono")
    address = models.TextField(blank=True, verbose_name="Dirección")
    contact_email = models.EmailField(blank=True, verbose_name="Correo de Contacto")

    def __str__(self):
        return self.name
