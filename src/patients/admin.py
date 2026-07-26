from django.contrib import admin
from .models import Patient

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('name', 'species', 'breed', 'sex', 'owner_name', 'created_by', 'created_at')
    list_filter = ('species', 'sex', 'created_by', 'created_at')
    search_fields = ('name', 'owner_name', 'owner_phone', 'owner_email', 'breed')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
