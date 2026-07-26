from django.db import models
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DetailView
from users.mixins import RoleRequiredMixin
from users.models import User
from .models import Patient
from .forms import PatientForm

class PatientListView(RoleRequiredMixin, ListView):
    model = Patient
    context_object_name = 'patients'
    allowed_roles = [User.Roles.CLINIC]

    def get_template_names(self):
        if self.request.headers.get('HX-Request') == 'true':
            return ['patients/partials/patient_table_rows.html']
        return ['patients/patient_list.html']

    def get_queryset(self):
        q = self.request.GET.get('q', '').strip()
        queryset = Patient.objects.filter(created_by=self.request.user.clinic_profile)
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) |
                Q(breed__icontains=q) |
                Q(owner_name__icontains=q)
            )
        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['role_display'] = self.request.user.get_role_display()
        return context


class PatientCreateView(RoleRequiredMixin, CreateView):
    model = Patient
    form_class = PatientForm
    template_name = 'patients/patient_form.html'
    success_url = reverse_lazy('patients:list')
    allowed_roles = [User.Roles.CLINIC]

    def form_valid(self, form):
        # Dynamically link the patient to the current user's clinic profile
        form.instance.created_by = self.request.user.clinic_profile
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['role_display'] = self.request.user.get_role_display()
        return context


class PatientDetailView(RoleRequiredMixin, DetailView):
    model = Patient
    template_name = 'patients/patient_detail.html'
    context_object_name = 'patient'
    allowed_roles = [User.Roles.CLINIC]

    def get_queryset(self):
        # Prevent accessing other clinic's patients
        return Patient.objects.filter(created_by=self.request.user.clinic_profile)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['role_display'] = self.request.user.get_role_display()
        # Fetch patient service orders and their individual tests
        context['orders'] = self.object.service_orders.all().prefetch_related('tests__test_catalog').order_by('-created_at')
        return context
