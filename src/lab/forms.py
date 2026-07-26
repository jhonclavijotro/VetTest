from django import forms
from patients.models import Patient
from .models import ServiceOrder, TestCatalog, TestOrder

class OrderCreateForm(forms.ModelForm):
    tests = forms.ModelMultipleChoiceField(
        queryset=TestCatalog.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        label="Exámenes Clínicos"
    )

    class Meta:
        model = ServiceOrder
        fields = ['patient']
        widgets = {
            'patient': forms.Select(attrs={
                'class': 'block w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-clinical-500 focus:border-clinical-500 transition-all bg-gray-50/30'
            })
        }

    def __init__(self, *args, **kwargs):
        clinic_profile = kwargs.pop('clinic_profile', None)
        super().__init__(*args, **kwargs)
        if clinic_profile:
            # Show only patients belonging to the active clinic
            self.fields['patient'].queryset = Patient.objects.filter(created_by=clinic_profile)


class TestOrderResultForm(forms.ModelForm):
    class Meta:
        model = TestOrder
        fields = ['result_notes', 'result_file']
        widgets = {
            'result_notes': forms.Textarea(attrs={
                'class': 'block w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-clinical-500 focus:border-clinical-500 transition-all bg-gray-50/30',
                'rows': 3,
                'placeholder': 'Ingresa notas o conclusiones del análisis...'
            }),
            'result_file': forms.ClearableFileInput(attrs={
                'class': 'block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-clinical-50 file:text-clinical-700 hover:file:bg-clinical-100 transition-all cursor-pointer'
            })
        }

