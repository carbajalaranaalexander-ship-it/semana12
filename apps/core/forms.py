from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from .models import Profile
from .validators import validate_email_unique, validate_phone_unique

class RegistroForm(UserCreationForm):
    """
    Formulario de registro con validaciones avanzadas.
    """
    email = forms.EmailField(
        required=True,
        validators=[validate_email_unique],
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo electrónico'})
    )
    first_name = forms.CharField(
        required=True,
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombres'})
    )
    last_name = forms.CharField(
        required=True,
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellidos'})
    )
    phone = forms.CharField(
        required=True,
        max_length=15,
        validators=[validate_phone_unique],
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Teléfono'})
    )
    dni = forms.CharField(
        required=True,
        max_length=8,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'DNI'})
    )
    birth_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    address = forms.CharField(
        required=False,
        max_length=200,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Dirección'})
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contraseña'})
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirmar contraseña'})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de usuario'}),
        }
        help_texts = {
            'username': 'Requerido. 150 caracteres o menos. Solo letras, dígitos y @/./+/-/_',
            'password1': 'Tu contraseña debe contener al menos 8 caracteres.',
        }
        error_messages = {
            'username': {
                'unique': "Este nombre de usuario ya existe.",
            },
        }

    def clean_first_name(self):
        """Validación y sanitización del campo first_name."""
        first_name = self.cleaned_data.get('first_name')
        if first_name:
            # Sanitización: eliminar espacios extra y convertir a título
            first_name = ' '.join(first_name.strip().split())
            first_name = first_name.title()
        return first_name

    def clean_last_name(self):
        """Validación y sanitización del campo last_name."""
        last_name = self.cleaned_data.get('last_name')
        if last_name:
            # Sanitización: eliminar espacios extra y convertir a título
            last_name = ' '.join(last_name.strip().split())
            last_name = last_name.title()
        return last_name

    def clean_email(self):
        """Validación adicional del email."""
        email = self.cleaned_data.get('email')
        if email:
            # Sanitización: convertir a minúsculas
            email = email.lower().strip()
        return email

    def clean_username(self):
        """Validación y sanitización del username."""
        username = self.cleaned_data.get('username')
        if username:
            # Sanitización: convertir a minúsculas y eliminar espacios
            username = username.lower().strip()
            # Verificar que no exista ya (aunque el modelo ya lo valida)
            if User.objects.filter(username__iexact=username).exists():
                raise ValidationError('Este nombre de usuario ya está en uso.')
        return username

    def clean_dni(self):
        """Validación del DNI."""
        dni = self.cleaned_data.get('dni')
        if dni:
            # Sanitización: eliminar espacios
            dni = dni.strip()
            # Validación adicional (ya tenemos el validador en el modelo)
            if len(dni) != 8 or not dni.isdigit():
                raise ValidationError('El DNI debe tener 8 dígitos numéricos.')
            
            # Verificar si el DNI ya existe
            if Profile.objects.filter(dni=dni).exists():
                raise ValidationError('Este DNI ya está registrado.')
        return dni

    def clean(self):
        """
        Validación cruzada: verificar que las contraseñas coinciden.
        """
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'Las contraseñas no coinciden.')
        
        # Podemos agregar más validaciones cruzadas aquí
        return cleaned_data

    def save(self, commit=True):
        """Guardar el usuario y su perfil."""
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            # Crear o actualizar el perfil
            profile, created = Profile.objects.get_or_create(user=user)
            profile.phone = self.cleaned_data['phone']
            profile.dni = self.cleaned_data['dni']
            profile.birth_date = self.cleaned_data.get('birth_date')
            profile.address = self.cleaned_data.get('address', '')
            profile.save()
        
        return user

class LoginForm(AuthenticationForm):
    """
    Formulario de login personalizado.
    """
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Usuario o Email'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contraseña'})
    )
    
    def clean_username(self):
        """Permitir login con username o email."""
        username = self.cleaned_data.get('username')
        if username:
            username = username.lower().strip()
            
            # Verificar si es un email
            if '@' in username:
                try:
                    user = User.objects.get(email__iexact=username)
                    username = user.username
                except User.DoesNotExist:
                    pass  # Dejar el username original para que falle la autenticación
        return username

class ProfileForm(forms.ModelForm):
    """
    Formulario para actualizar perfil.
    """
    class Meta:
        model = Profile
        fields = ['phone', 'dni', 'address', 'birth_date']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'dni': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
    
    def clean_dni(self):
        """Validar DNI."""
        dni = self.cleaned_data.get('dni')
        if dni:
            dni = dni.strip()
            if len(dni) != 8 or not dni.isdigit():
                raise ValidationError('El DNI debe tener 8 dígitos numéricos.')
            
            # Verificar si el DNI ya existe en otro perfil
            if Profile.objects.filter(dni=dni).exclude(pk=self.instance.pk).exists():
                raise ValidationError('Este DNI ya está registrado por otro usuario.')
        return dni

class UserUpdateForm(forms.ModelForm):
    """
    Formulario para actualizar datos del usuario.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    first_name = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def clean_email(self):
        """Validar email único."""
        email = self.cleaned_data.get('email')
        if email:
            email = email.lower().strip()
            if User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
                raise ValidationError('Este email ya está en uso por otro usuario.')
        return email
    
    def clean_username(self):
        """Validar username único."""
        username = self.cleaned_data.get('username')
        if username:
            username = username.lower().strip()
            if User.objects.filter(username=username).exclude(pk=self.instance.pk).exists():
                raise ValidationError('Este nombre de usuario ya está en uso.')
        return username