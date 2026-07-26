from django import forms
from .models import Patient

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            'name', 'species', 'breed', 'sex', 'birth_date',
            'owner_name', 'owner_phone', 'owner_email'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'block w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-clinical-500 focus:border-clinical-500 transition-all bg-gray-50/30',
                'placeholder': 'Ej. Max'
            }),
            'species': forms.Select(attrs={
                'class': 'block w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-clinical-500 focus:border-clinical-500 transition-all bg-gray-50/30'
            }),
            'breed': forms.TextInput(attrs={
                'class': 'block w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-clinical-500 focus:border-clinical-500 transition-all bg-gray-50/30',
                'placeholder': 'Ej. Poodle'
            }),
            'sex': forms.Select(attrs={
                'class': 'block w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-clinical-500 focus:border-clinical-500 transition-all bg-gray-50/30'
            }),
            'birth_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'block w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-clinical-500 focus:border-clinical-500 transition-all bg-gray-50/30'
            }),
            'owner_name': forms.TextInput(attrs={
                'class': 'block w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-clinical-500 focus:border-clinical-500 transition-all bg-gray-50/30',
                'placeholder': 'Ej. María Gómez'
            }),
            'owner_phone': forms.TextInput(attrs={
                'class': 'block w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-clinical-500 focus:border-clinical-500 transition-all bg-gray-50/30',
                'placeholder': 'Ej. +57 300 123 4567'
            }),
            'owner_email': forms.EmailInput(attrs={
                'class': 'block w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-clinical-500 focus:border-clinical-500 transition-all bg-gray-50/30',
                'placeholder': 'Ej. maria@ejemplo.com'
            }),
        }
