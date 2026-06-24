from django.contrib import admin
from django.contrib.auth.models import User, Group
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import Profile, AuditLog
import logging

logger = logging.getLogger('apps.core')

class ProfileInline(admin.StackedInline):
    """Inline para el perfil en el admin de usuario."""
    model = Profile
    can_delete = False
    verbose_name_plural = 'Perfil'
    fields = ('phone', 'dni', 'address', 'birth_date', 'is_active')
    readonly_fields = ('created_at', 'updated_at')
    extra = 0

class UserAdmin(BaseUserAdmin):
    """Personalización del admin de usuarios."""
    inlines = [ProfileInline]
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'get_phone', 'get_dni', 'created_at')
    list_filter = ('is_staff', 'is_active', 'date_joined', 'profile__is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'profile__dni', 'profile__phone')
    readonly_fields = ('last_login', 'date_joined', 'created_at')
    
    fieldsets = (
        ('Información Personal', {'fields': ('username', 'password', 'first_name', 'last_name', 'email')}),
        ('Permisos', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Fechas', {'fields': ('last_login', 'date_joined', 'created_at')}),
    )
    
    def created_at(self, obj):
        """Mostrar fecha de creación."""
        return obj.date_joined.strftime('%d/%m/%Y %H:%M')
    created_at.short_description = 'Creado'
    
    def get_phone(self, obj):
        """Obtener teléfono del perfil."""
        try:
            return obj.profile.phone
        except Profile.DoesNotExist:
            return '-'
    get_phone.short_description = 'Teléfono'
    
    def get_dni(self, obj):
        """Obtener DNI del perfil."""
        try:
            return obj.profile.dni
        except Profile.DoesNotExist:
            return '-'
    get_dni.short_description = 'DNI'
    
    def save_model(self, request, obj, form, change):
        """Registrar acciones en el admin."""
        if change:
            logger.info(f'Usuario {request.user.username} actualizó usuario {obj.username}')
        else:
            logger.info(f'Usuario {request.user.username} creó usuario {obj.username}')
        super().save_model(request, obj, form, change)

class AuditLogAdmin(admin.ModelAdmin):
    """Configuración del admin para logs de auditoría."""
    list_display = ('created_at', 'user', 'action', 'resource', 'ip_address', 'short_details')
    list_filter = ('action', 'resource', 'created_at')
    search_fields = ('user__username', 'user__email', 'resource', 'details', 'ip_address')
    readonly_fields = ('created_at', 'user', 'action', 'resource', 'details', 'ip_address', 'user_agent')
    date_hierarchy = 'created_at'
    
    def has_add_permission(self, request):
        """No permitir añadir logs manualmente."""
        return False
    
    def has_change_permission(self, request, obj=None):
        """No permitir editar logs."""
        return False
    
    def short_details(self, obj):
        """Mostrar versión corta de los detalles."""
        details = obj.details
        if isinstance(details, dict):
            return ', '.join([f"{k}: {v}" for k, v in list(details.items())[:2]])
        return str(details)[:50]
    short_details.short_description = 'Detalles'

class ProfileAdmin(admin.ModelAdmin):
    """Admin de perfiles."""
    list_display = ('user', 'full_name', 'dni', 'phone', 'age', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('user__username', 'user__email', 'dni', 'phone')
    readonly_fields = ('created_at', 'updated_at', 'age')
    fields = ('user', 'phone', 'dni', 'address', 'birth_date', 'is_active', 'age')
    
    @admin.display(description='Edad')
    def age(self, obj):
        """Campo calculado: edad del usuario."""
        return obj.age
    
    @admin.display(description='Nombre Completo')
    def full_name(self, obj):
        """Campo calculado: nombre completo."""
        return obj.full_name
    
    def get_actions(self, request):
        """Personalizar acciones masivas."""
        actions = super().get_actions(request)
        # Eliminar acción de eliminación masiva
        if 'delete_selected' in actions:
            del actions['delete_selected']
        return actions
    
    def activate_profiles(self, request, queryset):
        """Acción masiva: activar perfiles."""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} perfiles activados correctamente.')
    activate_profiles.short_description = 'Activar perfiles seleccionados'
    
    def deactivate_profiles(self, request, queryset):
        """Acción masiva: desactivar perfiles."""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} perfiles desactivados correctamente.')
    deactivate_profiles.short_description = 'Desactivar perfiles seleccionados'
    
    actions = [activate_profiles, deactivate_profiles]

# Re-registrar los modelos
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
admin.site.register(Profile, ProfileAdmin)
admin.site.register(AuditLog, AuditLogAdmin)

# Personalizar título del admin
admin.site.site_header = 'Administración del Sistema'
admin.site.site_title = 'Panel de Administración'
admin.site.index_title = 'Bienvenido al Panel de Administración'