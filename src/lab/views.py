import urllib.parse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import ListView, CreateView, DetailView, UpdateView
from django.http import FileResponse, Http404, HttpResponseForbidden, HttpResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from users.mixins import RoleRequiredMixin
from users.models import User
from .models import ServiceOrder, TestOrder, TestCatalog
from .forms import OrderCreateForm, TestOrderResultForm

class OrderListView(RoleRequiredMixin, ListView):
    model = ServiceOrder
    template_name = 'lab/order_list.html'
    context_object_name = 'orders'
    allowed_roles = [User.Roles.CLINIC]

    def get_queryset(self):
        # Filter service orders created by this clinic
        return ServiceOrder.objects.filter(clinic=self.request.user.clinic_profile).order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['role_display'] = self.request.user.get_role_display()
        return context


class OrderCreateView(RoleRequiredMixin, CreateView):
    model = ServiceOrder
    form_class = OrderCreateForm
    template_name = 'lab/order_form.html'
    allowed_roles = [User.Roles.CLINIC]

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['clinic_profile'] = self.request.user.clinic_profile
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        # Pre-select patient if patient_id is present in GET query params
        patient_id = self.request.GET.get('patient_id')
        if patient_id:
            initial['patient'] = patient_id
        return initial

    def form_valid(self, form):
        # Link the order to the current authenticated clinic
        form.instance.clinic = self.request.user.clinic_profile
        
        # Save ServiceOrder first to generate primary key and order number
        response = super().form_valid(form)
        
        # Instantiate a TestOrder for each selected TestCatalog from catalog
        selected_tests = form.cleaned_data['tests']
        for test_type in selected_tests:
            TestOrder.objects.create(
                service_order=self.object,
                test_catalog=test_type,
                status=TestOrder.TestStatus.PENDING
            )
            
        # Re-trigger cost calculation
        self.object.calculate_total()
        
        return response

    def get_success_url(self):
        return reverse('lab:order_detail', kwargs={'order_number': self.object.order_number})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['role_display'] = self.request.user.get_role_display()
        # Preload catalog for rendering a custom interactive UI
        context['tests_catalog'] = TestCatalog.objects.all().order_by('name')
        return context


class OrderDetailView(RoleRequiredMixin, DetailView):
    model = ServiceOrder
    template_name = 'lab/order_detail.html'
    context_object_name = 'order'
    allowed_roles = [User.Roles.CLINIC]

    def get_object(self, queryset=None):
        # Securely fetch by order number verifying it belongs to this clinic
        return get_object_or_404(
            ServiceOrder,
            order_number=self.kwargs.get('order_number'),
            clinic=self.request.user.clinic_profile
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['role_display'] = self.request.user.get_role_display()
        # Fetch related ordered tests
        context['test_orders'] = self.object.tests.all().select_related('test_catalog')
        return context


class LabWorklistView(RoleRequiredMixin, ListView):
    model = TestOrder
    template_name = 'lab/worklist.html'
    context_object_name = 'tests'
    allowed_roles = [User.Roles.ADMIN]

    def get_queryset(self):
        return TestOrder.objects.exclude(status=TestOrder.TestStatus.COMPLETED).select_related('service_order__patient', 'test_catalog').order_by('service_order__created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['role_display'] = self.request.user.get_role_display()
        context['completed_tests'] = TestOrder.objects.filter(status=TestOrder.TestStatus.COMPLETED).select_related('service_order__patient', 'test_catalog').order_by('-completed_at')[:20]
        context['upload_form'] = TestOrderResultForm()
        return context


@login_required
@require_POST
def update_test_status(request, pk):
    if not request.user.is_admin():
        return HttpResponseForbidden("Acceso denegado.")
        
    test_order = get_object_or_404(TestOrder, pk=pk)
    if test_order.status == TestOrder.TestStatus.PENDING:
        test_order.status = TestOrder.TestStatus.PROCESSING
        message = f"Examen {test_order.test_catalog.name} marcado En Proceso."
    elif test_order.status == TestOrder.TestStatus.PROCESSING:
        test_order.status = TestOrder.TestStatus.PENDING
        message = f"Examen {test_order.test_catalog.name} devuelto a Pendiente."
    else:
        message = "El examen ya está completado."
        
    test_order.save()
    
    response = render(request, 'lab/partials/test_status_badge.html', {'test': test_order})
    response['X-Alert'] = urllib.parse.quote(message)
    response['X-Alert-Type'] = 'success'
    return response


class TestOrderResultUploadView(RoleRequiredMixin, UpdateView):
    model = TestOrder
    form_class = TestOrderResultForm
    allowed_roles = [User.Roles.ADMIN]

    def form_valid(self, form):
        form.instance.status = TestOrder.TestStatus.COMPLETED
        test_order = form.save()
        
        response = redirect('lab:worklist')
        response['X-Alert'] = urllib.parse.quote(f"Resultados cargados con éxito para {test_order.test_catalog.name}")
        response['X-Alert-Type'] = 'success'
        return response

    def form_invalid(self, form):
        response = redirect('lab:worklist')
        error_msg = "Error al cargar los resultados. Por favor, intente de nuevo."
        if form.errors:
            error_msg = "Error: " + ", ".join([f"{v[0]}" for k, v in form.errors.items()])
        response['X-Alert'] = urllib.parse.quote(error_msg)
        response['X-Alert-Type'] = 'error'
        return response


def download_results_pdf(request, pk):
    test_order = get_object_or_404(TestOrder, pk=pk)
    if not test_order.result_file:
        raise Http404("El archivo de resultados no está disponible.")
    
    authorized = False
    if request.user.is_authenticated:
        if request.user.is_admin():
            authorized = True
        elif request.user.is_clinic() and test_order.service_order.clinic == request.user.clinic_profile:
            authorized = True
        elif request.user.is_owner() and test_order.service_order.patient.owner_email == request.user.email:
            authorized = True
    else:
        order_number = request.GET.get('order_number')
        owner_phone = request.GET.get('owner_phone')
        if (order_number == test_order.service_order.order_number and 
            owner_phone and 
            test_order.service_order.patient.owner_phone.strip() == owner_phone.strip()):
            authorized = True
            
    if not authorized:
        return HttpResponseForbidden("No tienes permisos para descargar este resultado.")
        
    response = FileResponse(test_order.result_file, content_type='application/pdf')
    filename = f"Resultado_{test_order.service_order.order_number}_{test_order.test_catalog.code}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
