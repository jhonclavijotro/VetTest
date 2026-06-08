from django.db import models

from owners.models import Owner


def pet_photo_path(instance, filename):
    return f"pets/{instance.name}/{filename}"


class Pet(models.Model):
    SPECIES_CHOICES = [
        ("dog", "Perro"),
        ("cat", "Gato"),
        ("bird", "Ave"),
        ("other", "Otro"),
    ]

    name = models.CharField(max_length=255)
    species = models.CharField(max_length=20, choices=SPECIES_CHOICES)
    breed = models.CharField(max_length=255, blank=True)
    age = models.IntegerField(blank=True, null=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    photo = models.ImageField(upload_to=pet_photo_path, blank=True)
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="pets")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_species_display()})"
