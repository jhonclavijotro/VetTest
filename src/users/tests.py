from django.test import TestCase, RequestFactory
from django.urls import reverse
from django.core.exceptions import PermissionDenied
from django.views.generic import View

# ======================================================================
# RUNTIME PATCH FOR PYTHON 3.14 COMPATIBILITY WITH DJANGO 5.0 TEST CLIENT
# ======================================================================
import django.template.context
from django.template.context import Context, BaseContext, RequestContext

def safe_context_copy(self):
    """
    Safe copy implementation that avoids calling super().__copy__() which
    raises AttributeError in Python 3.14 for BaseContext/Context objects.
    Correctly handles RequestContext which requires a 'request' argument.
    """
    if isinstance(self, RequestContext):
        duplicate = self.__class__(self.request)
    else:
        try:
            duplicate = self.__class__()
        except TypeError:
            duplicate = Context()
            
    if hasattr(self, 'dicts'):
        # Context.dicts contains the stack of variable dictionaries
        duplicate.dicts = self.dicts[:]
    else:
        duplicate.dicts = []
    
    # Copy other common template context attributes if they exist
    for attr in ['use_l10n', 'use_tz', 'autoescape']:
        if hasattr(self, attr):
            setattr(duplicate, attr, getattr(self, attr))
    return duplicate

# Override the broken copy methods with our safe runtime patch
Context.__copy__ = safe_context_copy
BaseContext.__copy__ = safe_context_copy
RequestContext.__copy__ = safe_context_copy
# ======================================================================

from .models import User
from .mixins import RoleRequiredMixin

# A mock class-based view to test our Mixin
class AdminOnlyView(RoleRequiredMixin, View):
    allowed_roles = [User.Roles.ADMIN]
    
    def get(self, request, *args, **kwargs):
        return "Access Granted"


class UsersAuthAndRBACTestCase(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        
        # Create users for all three roles
        self.admin_user = User.objects.create_user(
            username='admin_test',
            password='password123',
            role=User.Roles.ADMIN
        )
        self.clinic_user = User.objects.create_user(
            username='clinic_test',
            password='password123',
            role=User.Roles.CLINIC
        )
        self.owner_user = User.objects.create_user(
            username='owner_test',
            password='password123',
            role=User.Roles.OWNER
        )

    def test_anonymous_landing_page(self):
        """
        Verify anonymous user accessing Home gets the public landing page (200 OK).
        """
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'public_home.html')
        self.assertContains(response, "Diagnóstico Clínico Veterinario")

    def test_login_page_renders(self):
        """
        Verify login page renders successfully.
        """
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/login.html')
        self.assertContains(response, "Iniciar Sesión")
        self.assertContains(response, "Nombre de Usuario")

    def test_login_successful_and_redirect(self):
        """
        Verify login with correct credentials redirects to home.
        """
        response = self.client.post(reverse('login'), {
            'username': 'admin_test',
            'password': 'password123'
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('home'))

    def test_home_view_displays_correct_role_context(self):
        """
        Verify Home view displays custom dashboard elements per role.
        """
        # Test Admin Dashboard Elements
        self.client.login(username='admin_test', password='password123')
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['role'], User.Roles.ADMIN)
        self.assertContains(response, "Muestras en Proceso")
        self.assertContains(response, "Órdenes Completadas")
        self.assertContains(response, "Ingresos y Carga de Trabajo Reciente")
        self.client.logout()

        # Test Clinic Dashboard Elements
        self.client.login(username='clinic_test', password='password123')
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['role'], User.Roles.CLINIC)
        self.assertContains(response, "Monitoreo de Muestras Recientes")
        self.assertContains(response, "Mis Pacientes Registrados")
        self.client.logout()

        # Test Owner Dashboard Elements
        self.client.login(username='owner_test', password='password123')
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['role'], User.Roles.OWNER)
        self.assertContains(response, "Mis Mascotas y Resultados")

    def test_role_required_mixin_allows_correct_role(self):
        """
        Verify RoleRequiredMixin allows access if user has the proper role.
        """
        request = self.factory.get('/dummy-url/')
        request.user = self.admin_user
        
        view = AdminOnlyView.as_view()
        response = view(request)
        self.assertEqual(response, "Access Granted")

    def test_role_required_mixin_denies_wrong_role(self):
        """
        Verify RoleRequiredMixin raises PermissionDenied if user has incorrect role.
        """
        request = self.factory.get('/dummy-url/')
        request.user = self.clinic_user  # CLINIC user trying to access ADMIN view
        
        view = AdminOnlyView.as_view()
        with self.assertRaises(PermissionDenied):
            view(request)
