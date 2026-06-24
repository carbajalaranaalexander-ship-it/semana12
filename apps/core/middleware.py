from django.utils.deprecation import MiddlewareMixin
from django.http import HttpResponseForbidden
from django.contrib.auth.models import User
import logging
from datetime import datetime
import json

logger = logging.getLogger('apps.core')

class AuditMiddleware(MiddlewareMixin):
    """
    Middleware para auditoría de peticiones.
    """
    def process_request(self, request):
        """Interceptar antes de que llegue a la vista."""
        # Log de la petición
        logger.debug(f"Request: {request.method} {request.path} - User: {request.user if request.user.is_authenticated else 'Anonymous'}")
        
        # Guardar timestamp para calcular tiempo de respuesta
        request._start_time = datetime.now()
        
        # Verificar cabeceras de seguridad
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        if 'bot' in user_agent.lower() or 'crawler' in user_agent.lower():
            logger.info(f"Bot detectado: {user_agent}")
    
    def process_response(self, request, response):
        """Interceptar después de que la vista genere la respuesta."""
        # Calcular tiempo de procesamiento
        if hasattr(request, '_start_time'):
            elapsed = (datetime.now() - request._start_time).total_seconds()
            logger.debug(f"Response time: {elapsed:.3f}s - {request.path}")
            
            # Añadir cabecera de tiempo de respuesta
            response['X-Response-Time'] = f"{elapsed:.3f}s"
        
        # Añadir cabeceras de seguridad adicionales
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        
        return response
    
    def process_exception(self, request, exception):
        """Manejar excepciones no capturadas."""
        logger.error(f"Exception in {request.path}: {str(exception)}")
        # Aquí podrías enviar notificaciones de error

class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Middleware para añadir cabeceras de seguridad.
    """
    def process_response(self, request, response):
        # Política de Seguridad de Contenido (CSP)
        response['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; img-src 'self' data:; font-src 'self' https://cdn.jsdelivr.net;"
        
        # Referer Policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Permissions Policy
        response['Permissions-Policy'] = "geolocation=(), microphone=(), camera=()"
        
        return response

def log_audit(user, action, resource, details, request):
    """
    Función helper para registrar auditoría.
    """
    from .models import AuditLog
    
    AuditLog.objects.create(
        user=user if user and user.is_authenticated else None,
        action=action,
        resource=resource,
        details=details,
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )