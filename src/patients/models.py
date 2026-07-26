from django.db import models
from users.models import ClinicProfile

class Patient(models.Model):
    """
    Represents an animal patient receiving laboratory services.
    """
    class Species(models.TextChoices):
        CANINE = 'CANINE', 'Canino'
        FELINE = 'FELINE', 'Felino'
        EQUINE = 'EQUINE', 'Equino'
        BOVINE = 'BOVINE', 'Bovino'
        AVIAN = 'AVIAN', 'Ave'
        OTHER = 'OTHER', 'Otro'

    class Sexes(models.TextChoices):
        MALE = 'M', 'Macho'
        FEMALE = 'F', 'Hembra'
        UNKNOWN = 'U', 'Desconocido'

    name = models.CharField(max_length=100, verbose_name="Nombre de la Mascota")
    species = models.CharField(
        max_length=20,
        choices=Species.choices,
        default=Species.CANINE,
        verbose_name="Especie"
    )
    breed = models.CharField(max_length=100, blank=True, verbose_name="Raza")
    sex = models.CharField(
        max_length=20,
        choices=Sexes.choices,
        default=Sexes.UNKNOWN,
        verbose_name="Sexo"
    )
    birth_date = models.DateField(null=True, blank=True, verbose_name="Fecha de Nacimiento")

    # Owner details (Responsable del Paciente)
    owner_name = models.CharField(max_length=255, verbose_name="Nombre del Propietario")
    owner_phone = models.CharField(max_length=50, blank=True, verbose_name="Teléfono del Propietario")
    owner_email = models.EmailField(blank=True, verbose_name="Email del Propietario")

    # Linking patient to the referring clinic
    created_by = models.ForeignKey(
        ClinicProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='patients',
        verbose_name="Veterinaria de Referencia"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def age(self):
        if not self.birth_date:
            return "Desconocida"
        from datetime import date
        today = date.today()
        years = today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))
        if years > 0:
            return f"{years} años"
        months = (today.year - self.birth_date.year) * 12 + today.month - self.birth_date.month
        if months > 0:
            return f"{months} meses"
        days = (today - self.birth_date).days
        return f"{days} días"

    def __str__(self):
        return f"{self.name} ({self.get_species_display()} - {self.breed})"
