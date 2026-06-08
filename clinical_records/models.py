from django.db import models

from pets.models import Pet


def record_file_path(instance, filename):
    return f"records/{instance.pet.name}/{filename}"


class ClinicalRecord(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name="clinical_records")
    date = models.DateField(auto_now_add=True)
    diagnosis = models.TextField()
    treatment = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    pdf_attachment = models.FileField(upload_to=record_file_path, blank=True)

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"{self.pet.name} - {self.date}"
