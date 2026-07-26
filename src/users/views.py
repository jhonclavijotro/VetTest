import datetime
import json
from django.shortcuts import render
from django.views.generic import TemplateView
from django.db import models
from django.utils import timezone
from lab.models import ServiceOrder, TestOrder, TestCatalog
from patients.models import Patient

class HomeView(TemplateView):
    template_name = 'home.html'

    def get(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            context = self.get_public_context_data()
            return render(request, 'public_home.html', context)
        return super().get(request, *args, **kwargs)

    def get_public_context_data(self):
        context = {}
        # Fetch available test catalog for pricing/turnaround info
        context['tests_catalog'] = TestCatalog.objects.all().order_by('name')
        
        # Check if the user is searching for an order status
        order_number = self.request.GET.get('order_number', '').strip()
        owner_phone = self.request.GET.get('owner_phone', '').strip()
        
        if order_number:
            order = ServiceOrder.objects.filter(order_number=order_number).first()
            if order:
                # Secondary validation: check if owner phone matches patient's owner phone
                if owner_phone and order.patient.owner_phone.strip() == owner_phone:
                    context['search_result'] = {
                        'found': True,
                        'order': order,
                        'tests': order.tests.all().select_related('test_catalog')
                    }
                elif not owner_phone:
                    # Just general status lookup (safe)
                    context['search_result'] = {
                        'found': True,
                        'order': order,
                        'simple_status': True
                    }
                else:
                    context['search_result'] = {
                        'found': False,
                        'error_message': 'El teléfono del propietario no coincide con el registrado en la orden.'
                    }
            else:
                context['search_result'] = {
                    'found': False,
                    'error_message': f'No se encontró ninguna orden con el número {order_number}.'
                }
        return context

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['role'] = user.role
        context['role_display'] = user.get_role_display()
        
        if user.is_admin():
            # Real database aggregates for lab admin
            total_rev = ServiceOrder.objects.filter(paid=True).aggregate(total=models.Sum('total_amount'))['total'] or 0.00
            active_cnt = ServiceOrder.objects.exclude(status=ServiceOrder.OrderStatus.COMPLETED).count()
            completed_cnt = ServiceOrder.objects.filter(status=ServiceOrder.OrderStatus.COMPLETED).count()
            
            top_test = TestOrder.objects.values('test_catalog__name').annotate(count=models.Count('id')).order_by('-count').first()
            most_requested = top_test['test_catalog__name'] if top_test else "Ninguno"
            
            # Real live activity feed based on recent updates
            recent_orders = ServiceOrder.objects.select_related('patient', 'clinic').order_by('-created_at')[:3]
            recent_test_updates = TestOrder.objects.select_related('service_order', 'test_catalog').filter(completed_at__isnull=False).order_by('-completed_at')[:3]
            
            recent_activity = []
            for order in recent_orders:
                recent_activity.append({
                    'time': order.created_at,
                    'desc': f"Nueva orden {order.order_number} creada por {order.clinic.name} para {order.patient.name}"
                })
            for to in recent_test_updates:
                recent_activity.append({
                    'time': to.completed_at,
                    'desc': f"Examen {to.test_catalog.name} de la orden {to.service_order.order_number} marcado como completado."
                })
            
            # Sort activity by time descending
            recent_activity.sort(key=lambda x: x['time'], reverse=True)
            
            # Helper to format activity times dynamically
            now = timezone.now()
            formatted_activity = []
            for act in recent_activity[:5]:
                diff = now - act['time']
                if diff.total_seconds() < 60:
                    time_desc = "Hace un momento"
                elif diff.total_seconds() < 3600:
                    time_desc = f"Hace {int(diff.total_seconds() // 60)} min"
                elif diff.total_seconds() < 86400:
                    time_desc = f"Hace {int(diff.total_seconds() // 3600)} horas"
                else:
                    time_desc = f"Hace {diff.days} días"
                formatted_activity.append({'time': time_desc, 'desc': act['desc']})
            
            # Real chart data for the last 7 days
            today = timezone.localdate()
            chart_labels = []
            chart_revenue = []
            chart_orders_cnt = []
            
            dias_semana = {
                'Monday': 'Lunes', 'Tuesday': 'Martes', 'Wednesday': 'Miércoles',
                'Thursday': 'Jueves', 'Friday': 'Viernes', 'Saturday': 'Sábado', 'Sunday': 'Domingo'
            }
            
            for i in range(6, -1, -1):
                day = today - datetime.timedelta(days=i)
                day_orders = ServiceOrder.objects.filter(created_at__date=day)
                revenue = day_orders.filter(paid=True).aggregate(total=models.Sum('total_amount'))['total'] or 0
                day_name = dias_semana.get(day.strftime("%A"), day.strftime("%A"))
                chart_labels.append(day_name)
                chart_revenue.append(float(revenue))
                chart_orders_cnt.append(day_orders.count())
            
            context['dashboard_data'] = {
                'total_revenue': float(total_rev),
                'active_orders': active_cnt,
                'completed_orders': completed_cnt,
                'most_requested_test': most_requested,
                'recent_activity': formatted_activity,
                'chart_labels': json.dumps(chart_labels),
                'chart_revenue': json.dumps(chart_revenue),
                'chart_orders': json.dumps(chart_orders_cnt),
            }
            
        elif user.is_clinic():
            profile = getattr(user, 'clinic_profile', None)
            clinic_name = profile.name if profile else "Clínica Veterinaria"
            
            patients_cnt = Patient.objects.filter(created_by=profile).count() if profile else 0
            pending_cnt = TestOrder.objects.filter(service_order__clinic=profile, status__in=[TestOrder.TestStatus.PENDING, TestOrder.TestStatus.PROCESSING]).count() if profile else 0
            ready_cnt = TestOrder.objects.filter(service_order__clinic=profile, status=TestOrder.TestStatus.COMPLETED).count() if profile else 0
            
            recent_orders = ServiceOrder.objects.filter(clinic=profile).select_related('patient').order_by('-created_at')[:5] if profile else []
            recent_patients_data = []
            for order in recent_orders:
                recent_patients_data.append({
                    'name': order.patient.name,
                    'breed': order.patient.breed,
                    'status': order.get_status_display(),
                    'order_number': order.order_number,
                })
                
            context['clinic_name'] = clinic_name
            context['dashboard_data'] = {
                'my_patients': patients_cnt,
                'pending_results': pending_cnt,
                'ready_results': ready_cnt,
                'recent_patients': recent_patients_data
            }
            
        elif user.is_owner():
            my_pets = Patient.objects.filter(owner_email=user.email)
            pets_data = []
            for pet in my_pets:
                latest_order = ServiceOrder.objects.filter(patient=pet).order_by('-created_at').first()
                last_test_date = latest_order.created_at.strftime("%d/%m/%Y") if latest_order else "Ninguno"
                completed_tests = TestOrder.objects.filter(service_order__patient=pet, status=TestOrder.TestStatus.COMPLETED).select_related('test_catalog')
                
                pets_data.append({
                    'name': pet.name,
                    'species': pet.get_species_display(),
                    'breed': pet.breed,
                    'last_test': last_test_date,
                    'completed_tests': completed_tests,
                })
                
            context['dashboard_data'] = {
                'my_pets': my_pets.count(),
                'available_results': sum(len(p['completed_tests']) for p in pets_data),
                'pets': pets_data
            }
            
        return context
