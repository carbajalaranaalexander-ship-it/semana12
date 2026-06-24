from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
import re

# Validadores reutilizables
validate_phone_number = RegexValidator(
    regex=r'^\+?1?\d{9,15}$',
    message="El número de teléfono debe tener formato internacional."
)

validate_username = RegexValidator(
    regex=r'^[\w.@+-]+$',
    message="El nombre de usuario solo puede contener letras, números y los caracteres @/./+/-/_."
)

def validate_dni(value):
    """Valida que el DNI sea válido (Perú)."""
    if not re.match(r'^[0-9]{8}$', value):
        raise ValidationError('El DNI debe tener 8 dígitos numéricos.')
    
    # Verificar dígito de control (opcional)
    # Aquí puedes implementar la validación del dígito verificador si lo deseas
    return value

def validate_email_unique(value):
    """
    Validador personalizado para email único.
    Se usa en el formulario.
    """
    from django.contrib.auth.models import User
    if User.objects.filter(email__iexact=value).exists():
        raise ValidationError('Este correo electrónico ya está registrado.')
    return value

def validate_phone_unique(value):
    """
    Validador personalizado para teléfono único.
    Se usa en el formulario.
    """
    from .models import Profile
    if Profile.objects.filter(phone=value).exists():
        raise ValidationError('Este número de teléfono ya está registrado.')
    return value