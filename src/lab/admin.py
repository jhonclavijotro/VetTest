from django.contrib import admin
from .models import TestCatalog, ServiceOrder, TestOrder

class TestOrderInline(admin.TabularInline):
    model = TestOrder
    extra = 1
    fields = ('test_catalog', 'status', 'result_notes', 'result_file', 'completed_at')
    readonly_fields = ('completed_at',)


@admin.register(TestCatalog)
class TestCatalogAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'price', 'estimated_hours')
    search_fields = ('name', 'code')
    ordering = ('name',)


@admin.register(ServiceOrder)
class ServiceOrderAdmin(admin.ModelAdmin):
    inlines = [TestOrderInline]
    list_display = ('order_number', 'patient', 'clinic', 'status', 'total_amount', 'paid', 'created_at')
    list_filter = ('status', 'paid', 'created_at', 'clinic')
    search_fields = ('order_number', 'patient__name', 'patient__owner_name', 'clinic__name')
    readonly_fields = ('order_number', 'total_amount', 'qr_code_image', 'created_at', 'updated_at')
    ordering = ('-created_at',)


@admin.register(TestOrder)
class TestOrderAdmin(admin.ModelAdmin):
    list_display = ('service_order', 'test_catalog', 'status', 'completed_at')
    list_filter = ('status', 'completed_at', 'test_catalog')
    search_fields = ('service_order__order_number', 'test_catalog__name', 'service_order__patient__name')
    readonly_fields = ('completed_at',)
