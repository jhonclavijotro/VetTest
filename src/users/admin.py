from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, ClinicProfile

class ClinicProfileInline(admin.StackedInline):
    model = ClinicProfile
    can_delete = False
    verbose_name_plural = 'Perfil de Veterinaria'

class CustomUserAdmin(UserAdmin):
    inlines = (ClinicProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Información de Rol', {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Información de Rol', {'fields': ('role',)}),
    )

admin.site.register(User, CustomUserAdmin)
admin.site.register(ClinicProfile)
