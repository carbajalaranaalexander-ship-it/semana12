from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from django.db.models import Q
import json
import logging

from .forms import RegistroForm, LoginForm, ProfileForm, UserUpdateForm
from .models import Profile, AuditLog
from .middleware import log_audit

logger = logging.getLogger('apps.core')

def registro(request):
    """Vista de registro de usuario."""
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        
        # Validación del formulario
        if form.is_valid():
            try:
                user = form.save()
                
                # Registro en auditoría
                AuditLog.objects.create(
                    user=user,
                    action='CREATE',
                    resource='User',
                    details={'username': user.username, 'email': user.email},
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')
                )
                
                # Autenticar y loguear al usuario automáticamente
                authenticated_user = authenticate(
                    username=user.username,
                    password=form.cleaned_data['password1']
                )
                if authenticated_user:
                    login(request, authenticated_user)
                    messages.success(request, '¡Registro exitoso! Bienvenido a la plataforma.')
                    return redirect('dashboard')
                else:
                    messages.warning(request, 'Registro exitoso, pero no se pudo iniciar sesión automáticamente.')
                    return redirect('login')
                    
            except ValidationError as e:
                messages.error(request, f'Error al guardar: {str(e)}')
                logger.error(f'Error en registro: {str(e)}')
        else:
            # Mostrar errores del formulario
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
                    logger.debug(f'Error en campo {field}: {error}')
        
        return render(request, 'core/registro.html', {'form': form})
    
    else:
        form = RegistroForm()
    
    return render(request, 'core/registro.html', {'form': form})

def login_view(request):
    """Vista de inicio de sesión."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                
                # Registrar en auditoría
                AuditLog.objects.create(
                    user=user,
                    action='LOGIN',
                    resource='Session',
                    details={'username': user.username},
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')
                )
                
                messages.success(request, f'¡Bienvenido {user.get_full_name() or user.username}!')
                
                # Redirigir a la página de destino o al dashboard
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
            else:
                messages.error(request, 'Usuario o contraseña incorrectos.')
                logger.warning(f'Intento de login fallido para usuario: {username}')
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
        
        return render(request, 'core/login.html', {'form': form})
    
    else:
        form = LoginForm()
    
    return render(request, 'core/login.html', {'form': form})

def logout_view(request):
    """Vista de cierre de sesión."""
    if request.user.is_authenticated:
        # Registrar en auditoría
        AuditLog.objects.create(
            user=request.user,
            action='LOGOUT',
            resource='Session',
            details={'username': request.user.username},
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        username = request.user.username
        logout(request)
        messages.info(request, f'Sesión cerrada correctamente. ¡Hasta luego {username}!')
    
    return redirect('login')

@login_required
def dashboard(request):
    """Dashboard protegido."""
    # Obtener estadísticas
    total_users = User.objects.count()
    recent_activities = AuditLog.objects.filter(user=request.user)[:10]
    
    context = {
        'user': request.user,
        'profile': request.user.profile,
        'total_users': total_users,
        'recent_activities': recent_activities,
    }
    
    return render(request, 'core/dashboard.html', context)

@login_required
def perfil_view(request):
    """Vista de perfil de usuario."""
    if request.method == 'POST':
        # Actualizar información del usuario
        user_form = UserUpdateForm(request.POST, instance=request.user)
        # Actualizar información del perfil
        profile_form = ProfileForm(request.POST, instance=request.user.profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            
            # Registrar en auditoría
            AuditLog.objects.create(
                user=request.user,
                action='UPDATE',
                resource='Profile',
                details={'updated_by': request.user.username},
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('dashboard')
        else:
            for field, errors in user_form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
            for field, errors in profile_form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileForm(instance=request.user.profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    
    return render(request, 'core/perfil.html', context)

@login_required
def audit_logs_view(request):
    """Vista de logs de auditoría (solo para superusuarios)."""
    if not request.user.is_superuser:
        messages.error(request, 'No tienes permisos para acceder a esta sección.')
        return redirect('dashboard')
    
    logs = AuditLog.objects.select_related('user').all()[:50]
    return render(request, 'core/audit_logs.html', {'logs': logs})

def csrf_failure(request, reason=""):
    """Vista para manejar errores CSRF."""
    logger.error(f'CSRF Failure: {reason}')
    messages.error(request, 'Error de seguridad: Token CSRF inválido. Por favor, recarga la página.')
    return render(request, 'core/error.html', {'message': 'Error de CSRF'}, status=403)

# Vistas de API para pruebas
@csrf_exempt
@require_http_methods(["POST"])
def test_ajax_view(request):
    """Vista de prueba para AJAX con CSRF."""
    try:
        data = json.loads(request.body)
        return JsonResponse({'status': 'success', 'data': data})
    except:
        return JsonResponse({'status': 'error', 'message': 'Datos inválidos'}, status=400)