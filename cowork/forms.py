import re
from datetime import timedelta

from django import forms
from django.contrib.auth import get_user_model, password_validation
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q

from .grupos import GRUPO_ADMINISTRADORES, GRUPOS_DEL_SISTEMA
from .models import Espacio, Reserva, Sede, TipoEspacio, Usuario
from .reportes_dto import Formato, TipoReporte
from .services import ServicioReportes


class FormularioBootstrap:
    """Completa la clase de Bootstrap en los campos que no la declaran en sus widgets
    (los que no vienen del modelo, como las contraseñas)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            if str(getattr(campo, 'empty_label', '') or '') in ('- Select an option -', '---------'):
                campo.empty_label = 'Selecciona una opción'
            if isinstance(campo.widget, forms.CheckboxInput):
                campo.widget.attrs.setdefault('class', 'form-check-input')
            else:
                campo.widget.attrs.setdefault(
                    'class', 'form-select' if isinstance(campo.widget, forms.Select) else 'form-control',
                )


class UsuarioForm(FormularioBootstrap, forms.ModelForm):
    nombre_usuario = forms.CharField(
        max_length=150, label='Nombre de acceso',
        validators=get_user_model()._meta.get_field('username').validators,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 'placeholder': 'Nombre de acceso...', 'autocomplete': 'username',
        }),
    )
    password = forms.CharField(
        label='Contraseña', required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 'placeholder': 'Contraseña...', 'autocomplete': 'new-password',
        }),
        help_text='Obligatoria al crear. Deja vacío al editar para conservar la contraseña.',
    )

    class Meta:
        model = Usuario
        fields = ['nombre', 'apellido', 'correo', 'rol']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre...'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido...'}),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control', 'placeholder': 'correo@ejemplo.com', 'autocomplete': 'email',
            }),
            'rol': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, actor, **kwargs):
        self.actor = actor
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['nombre_usuario'].initial = self.instance.cuenta.get_username()
            self.fields['nombre_usuario'].disabled = True

    def clean_nombre_usuario(self):
        nombre = self.cleaned_data['nombre_usuario']
        if not self.instance.pk and get_user_model().objects.filter(username=nombre).exists():
            raise ValidationError('Ya existe una cuenta con este nombre de acceso.')
        return nombre

    def clean_password(self):
        password = self.cleaned_data['password']
        if not self.instance.pk and not password:
            raise ValidationError('Indica una contraseña para la nueva cuenta.')
        if password:
            cuenta = self.instance.cuenta if self.instance.pk else get_user_model()(
                username=self.cleaned_data.get('nombre_usuario', ''),
                email=self.cleaned_data.get('correo', ''),
                first_name=self.cleaned_data.get('nombre', ''),
                last_name=self.cleaned_data.get('apellido', ''),
            )
            password_validation.validate_password(password, cuenta)
        return password

    @transaction.atomic
    def save(self, commit=True):
        if not commit:
            raise ValueError('El usuario y su cuenta deben guardarse juntos.')
        usuario = super().save(commit=False)
        if not usuario.pk:
            usuario.cuenta = get_user_model().objects.create_user(
                username=self.cleaned_data['nombre_usuario'],
                password=self.cleaned_data['password'],
            )
        elif self.cleaned_data['password']:
            usuario.cuenta.set_password(self.cleaned_data['password'])
            usuario.cuenta.save(update_fields=['password'])
        usuario.guardar(self.actor)
        return usuario


class RegistroForm(FormularioBootstrap, UserCreationForm):
    """UserCreationForm sobre el modelo de usuario propio (AUTH_USER_MODEL)."""

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ['username', 'first_name', 'last_name', 'email', 'telefono']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Nombre de usuario...', 'autocomplete': 'username',
            }),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre...'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellidos...'}),
            'email': forms.EmailInput(attrs={
                'class': 'form-control', 'placeholder': 'correo@ejemplo.com', 'autocomplete': 'email',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': '+56 9 1234 5678', 'type': 'tel', 'autocomplete': 'tel',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in ('first_name', 'email'):
            self.fields[campo].required = True
        self.fields['telefono'].help_text = 'Opcional. Entre 8 y 15 dígitos, con o sin + al inicio (por ejemplo +56 9 1234 5678).'

    def clean_telefono(self):
        telefono = (self.cleaned_data.get('telefono') or '').strip()
        if not telefono:
            return None
        compacto = re.sub(r'[\s().-]', '', telefono)
        if not re.fullmatch(r'\+?\d{8,15}', compacto):
            raise ValidationError('Ingresa un teléfono válido: entre 8 y 15 dígitos, con o sin + al inicio.')
        return telefono

    def clean_email(self):
        correo = self.cleaned_data['email'].strip().lower()
        if (
            Usuario.objects.filter(correo__iexact=correo).exists()
            or get_user_model().objects.filter(email__iexact=correo).exists()
        ):
            raise ValidationError('Ya existe un usuario con este correo.')
        return correo


class CambiarEstadoUsuarioForm(forms.ModelForm):
    """Habilita o deshabilita un usuario sin eliminarlo (eliminado lógico)."""

    class Meta:
        model = Usuario
        fields = ['activo']
        widgets = {'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'})}


class SedeForm(FormularioBootstrap, forms.ModelForm):
    class Meta:
        model = Sede
        fields = ['nombre', 'direccion', 'ciudad', 'activa']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la sede...'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Calle y número...'}),
            'ciudad': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ciudad...'}),
            'activa': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CambiarEstadoSedeForm(forms.ModelForm):
    """Habilita o deshabilita una sede sin eliminarla (eliminado lógico)."""

    class Meta:
        model = Sede
        fields = ['activa']
        widgets = {'activa': forms.CheckboxInput(attrs={'class': 'form-check-input'})}


class TipoEspacioForm(FormularioBootstrap, forms.ModelForm):
    class Meta:
        model = TipoEspacio
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del tipo de espacio...'}),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Para qué sirve este tipo de espacio...',
            }),
        }


class EspacioForm(FormularioBootstrap, forms.ModelForm):
    class Meta:
        model = Espacio
        fields = [
            'sede', 'tipo', 'nombre', 'capacidad', 'estado',
            'descripcion_publica', 'observaciones_privadas',
        ]
        widgets = {
            'sede': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del espacio...'}),
            'capacidad': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'placeholder': 'Cantidad de personas...',
            }),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'descripcion_publica': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Lo que ven los miembros al reservar...',
            }),
            'observaciones_privadas': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Notas internas, solo para administración...',
            }),
        }


class CambiarEstadoEspacioForm(forms.ModelForm):
    """Cambia el estado de un espacio (disponible, en mantenimiento o inactivo) sin eliminarlo."""

    class Meta:
        model = Espacio
        fields = ['estado']
        widgets = {'estado': forms.Select(attrs={'class': 'form-select'})}


class SalaForm(EspacioForm):
    """Crea salas reservables: solo tipos «Sala…» y sedes activas; quedan disponibles."""

    class Meta(EspacioForm.Meta):
        fields = ['sede', 'tipo', 'nombre', 'capacidad', 'descripcion_publica', 'observaciones_privadas']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sede'].queryset = Sede.objects.filter(activa=True)
        self.fields['tipo'].queryset = TipoEspacio.objects.filter(nombre__istartswith='sala')
        self.fields['tipo'].label = 'Tipo de sala'


class ReservaForm(FormularioBootstrap, forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ['usuario', 'espacio', 'inicio', 'fin', 'cantidad_personas', 'observaciones']
        widgets = {
            'usuario': forms.Select(attrs={'class': 'form-select'}),
            'espacio': forms.Select(attrs={'class': 'form-select'}),
            'inicio': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M', attrs={'class': 'form-control', 'type': 'datetime-local'},
            ),
            'fin': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M', attrs={'class': 'form-control', 'type': 'datetime-local'},
            ),
            'cantidad_personas': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'placeholder': 'Cantidad de personas...',
            }),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Indicaciones para la reserva (opcional)...',
            }),
        }

    def __init__(self, *args, actor, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['espacio'].queryset = Espacio.objects.filter(
            estado=Espacio.Estado.DISPONIBLE, sede__activa=True,
        ).select_related('sede', 'tipo')
        self.fields['usuario'].queryset = Usuario.objects.filter(activo=True, cuenta__is_active=True)
        self.fields['cantidad_personas'].widget.attrs['min'] = 1
        self._inicio_anterior = self.instance.inicio if self.instance.pk else None
        if self.instance.pk:
            self.fields['usuario'].initial = self.instance.usuario_id
            self.fields['usuario'].disabled = True
        elif actor.rol != Usuario.Rol.ADMINISTRADOR:
            self.instance.usuario = actor
            self.fields['usuario'].initial = actor.pk
            self.fields['usuario'].disabled = True

    def clean(self):
        datos = super().clean()
        try:
            Reserva.validar_periodo_solicitado(datos.get('inicio'), datos.get('fin'), self._inicio_anterior)
        except ValidationError as error:
            for campo, mensajes in error.message_dict.items():
                for mensaje in mensajes:
                    self.add_error(campo, mensaje)
        return datos


class CancelacionForm(FormularioBootstrap, forms.Form):
    motivo = forms.CharField(label='Motivo de cancelación', widget=forms.Textarea(attrs={'rows': 3}))


class ReporteForm(FormularioBootstrap, forms.Form):
    """Valida los parámetros de un reporte; la pantalla y la API comparten esta lógica."""

    MAXIMO_DIAS = 366

    tipo = forms.ChoiceField(label='Reporte', choices=[
        (TipoReporte.RESERVAS.value, 'Detalle de reservas'),
        (TipoReporte.DIARIO.value, 'Uso diario por espacio'),
    ])
    formato = forms.ChoiceField(choices=[(Formato.PDF.value, 'PDF'), (Formato.EXCEL.value, 'Excel (xlsx)')])
    desde = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    hasta = forms.DateField(
        label='Hasta (incluido)', required=False, widget=forms.DateInput(attrs={'type': 'date'}),
    )
    usuario = forms.ModelChoiceField(
        Usuario.objects.all(), required=False, empty_label='Todos',
        help_text='Solo para el detalle de reservas.',
    )
    espacio = forms.ModelChoiceField(
        Espacio.objects.select_related('sede'), required=False, empty_label='Todos',
        help_text='Solo para el detalle de reservas.',
    )
    estado = forms.ChoiceField(
        choices=[('', 'Todos')] + Reserva.Estado.choices, required=False,
        help_text='Solo para el detalle de reservas.',
    )

    def clean(self):
        datos = super().clean()
        desde, hasta = datos.get('desde'), datos.get('hasta')
        if desde and hasta and hasta < desde:
            self.add_error('hasta', 'La fecha final no puede ser anterior a la inicial.')
        elif datos.get('tipo') == TipoReporte.DIARIO.value:
            if not desde or not hasta:
                self.add_error(None, 'El reporte diario requiere las fechas desde y hasta.')
            elif (hasta - desde).days >= self.MAXIMO_DIAS:
                self.add_error('hasta', f'El reporte diario admite hasta {self.MAXIMO_DIAS} días.')
        return datos

    def generar(self, actor):
        datos = self.cleaned_data
        filtros = {'desde': datos['desde'], 'hasta': None}
        if datos['hasta']:
            # La fecha final se incluye completa: el período termina al iniciar el día siguiente.
            filtros['hasta'] = datos['hasta'] + timedelta(days=1)
        if datos['tipo'] == TipoReporte.RESERVAS.value:
            filtros.update(
                usuario_id=datos['usuario'].pk if datos['usuario'] else None,
                espacio_id=datos['espacio'].pk if datos['espacio'] else None,
                estado=datos['estado'] or None,
            )
        return ServicioReportes.generarDocumento(datos['tipo'], datos['formato'], actor, **filtros)


class PermisoField(forms.ModelMultipleChoiceField):
    """Muestra cada permiso como «modelo: descripción» en lugar de «app | modelo | nombre»."""

    def label_from_instance(self, permiso):
        return f'{permiso.content_type.name.capitalize()}: {permiso.name}'


class CuentaGrupoField(forms.ModelMultipleChoiceField):
    def label_from_instance(self, cuenta):
        perfil = getattr(cuenta, 'perfil_cowork', None)
        nombre = str(perfil) if perfil else cuenta.get_full_name()
        return f'{cuenta.get_username()} — {nombre}' if nombre else cuenta.get_username()


class FormularioGrupo(FormularioBootstrap, forms.ModelForm):
    """Grupo de Django (auth.Group): nombre, permisos y usuarios que pertenecen a él."""

    permissions = PermisoField(
        label='Permisos',
        # Solo los permisos que usa la plataforma: modelos de cowork y grupos.
        queryset=Permission.objects.filter(
            Q(content_type__app_label='cowork') | Q(content_type__app_label='auth', content_type__model='group'),
        ).select_related('content_type').order_by('content_type__model', 'codename'),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )
    usuarios = CuentaGrupoField(
        label='Usuarios',
        # user_set relaciona el grupo con las cuentas (AUTH_USER_MODEL = Cuenta).
        queryset=get_user_model().objects.select_related('perfil_cowork').order_by('username'),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
    )

    class Meta:
        model = Group
        fields = ['name', 'permissions']
        labels = {'name': 'Nombre del grupo'}
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del grupo...'}),
            'permissions': forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, actor=None, **kwargs):
        self.actor = actor
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['usuarios'].initial = self.instance.user_set.all()
            if self.instance.name in GRUPOS_DEL_SISTEMA:
                self.fields['name'].disabled = True
                self.fields['name'].help_text = 'Es un grupo del sistema: su nombre no se puede cambiar.'

    def clean(self):
        datos = super().clean()
        usuarios = datos.get('usuarios')
        cuenta_actor = getattr(self.actor, 'cuenta', None)
        if (
            self.instance.name == GRUPO_ADMINISTRADORES and cuenta_actor is not None
            and usuarios is not None and cuenta_actor not in usuarios
        ):
            raise ValidationError('No puedes quitarte del grupo Administradores.')
        return datos

    @transaction.atomic
    def save(self, commit=True):
        grupo = super().save(commit=commit)
        if commit:
            grupo.user_set.set(self.cleaned_data['usuarios'])
        return grupo
