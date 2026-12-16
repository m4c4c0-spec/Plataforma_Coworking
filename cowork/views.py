import logging
from functools import cached_property

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.core.exceptions import ImproperlyConfigured, PermissionDenied, ValidationError
from django.db import IntegrityError
from django.db.models import Count
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.utils.decorators import method_decorator
from django.utils.http import content_disposition_header
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.authentication import SessionAuthentication
from rest_framework.exceptions import APIException, NotFound
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated
from rest_framework.renderers import BrowsableAPIRenderer, JSONRenderer, TemplateHTMLRenderer
from rest_framework.response import Response
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import joinedload
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema

from .database import sesion_mysql
from .grupos import GRUPOS_DEL_SISTEMA
from .forms import (
    FormularioGrupo,
    CambiarEstadoEspacioForm, CambiarEstadoSedeForm, CambiarEstadoUsuarioForm, CancelacionForm,
    EspacioForm, RegistroForm, ReporteForm, ReservaForm, SalaForm, SedeForm, TipoEspacioForm, UsuarioForm,
)
from .models import Espacio, EventoAuditoria, HistorialEstadoReserva, Reserva, Sede, TipoEspacio, Usuario, exigir_permiso
from .models_sqlalchemy import EspacioSQL, ReservaSQL, SedeSQL, TipoEspacioSQL, UsuarioSQL
from .serializers_mysql import (
    EspacioSerializer, PaginacionSerializer, ReservaSerializer,
    SedeSerializer, TipoEspacioSerializer, UsuarioSerializer,
)
from .serializer import (
    CancelacionSerializer, EspacioGestionSerializer, EventoAuditoriaSerializer,
    HistorialEstadoReservaSerializer, ReservaGestionSerializer, SedeGestionSerializer,
    TipoEspacioGestionSerializer, UsuarioGestionSerializer,
)
from .services import ServicioReportes

logger = logging.getLogger(__name__)


def agregar_errores(form, error):
    if isinstance(error, IntegrityError):
        form.add_error(None, 'No se pudo guardar: existe un registro con esos datos. Revisa el formulario.')
    elif hasattr(error, 'message_dict'):
        for campo, errores in error.message_dict.items():
            for mensaje in errores:
                form.add_error(campo if campo in form.fields else None, mensaje)
    else:
        for mensaje in error.messages:
            form.add_error(None, mensaje)


def respuesta_archivo(contenido, nombre, tipo_contenido):
    return HttpResponse(contenido, content_type=tipo_contenido, headers={
        'Content-Disposition': content_disposition_header(True, nombre),
    })


# Pantallas HTML: páginas públicas, autenticación y gestión por recurso.


class HTMLViewSet(viewsets.ViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [AllowAny]
    renderer_classes = [TemplateHTMLRenderer]

    def perform_content_negotiation(self, request, force=False):
        # Las pantallas conservan su respuesta HTML para cualquier Accept.
        return super().perform_content_negotiation(request, force=True)

    def handle_exception(self, exc):
        if isinstance(exc, Http404):
            return render(self.request, 'cowork/404.html', status=404)
        return super().handle_exception(exc)


def bienvenida(request):
    """Página pública de bienvenida; sin sesión iniciada incluye el formulario de registro."""
    contexto = {} if request.user.is_authenticated else {'registro_form': RegistroForm()}
    return render(request, 'cowork/bienvenida.html', contexto)


def inicio(request):
    """Renderiza la página que presenta las características de la aplicación.

    Con sesión iniciada usa request.session: lee y elimina el mensaje de bienvenida
    (se muestra una sola vez), cuenta las visitas de la sesión y muestra cuándo expira.
    """
    if not request.user.is_authenticated:
        return render(request, 'cowork/inicio.html')

    # Obtener y luego remover el dato de la sesión (lo guardó el inicio de sesión).
    mensaje_bienvenida = request.session.get('mensaje_bienvenida')
    if 'mensaje_bienvenida' in request.session:
        del request.session['mensaje_bienvenida']

    # Almacenar y modificar datos en la sesión.
    request.session['visitas_inicio'] = request.session.get('visitas_inicio', 0) + 1

    inicio_sesion = request.session.get('inicio_sesion')
    sesion = {
        'mensaje_bienvenida': mensaje_bienvenida,
        'visitas': request.session['visitas_inicio'],
        'inicio': parse_datetime(inicio_sesion) if inicio_sesion else None,
        # Sin actividad durante SESSION_COOKIE_AGE la sesión vence; también al cerrar el navegador.
        'expira': request.session.get_expiry_date(),
        'minutos': settings.SESSION_COOKIE_AGE // 60,
        'cierra_con_navegador': request.session.get_expire_at_browser_close(),
    }
    logger.info(
        'Sesión: "%s" visitó el inicio (visita %s de la sesión; expira %s).', request.user.get_username(),
        sesion['visitas'], timezone.localtime(sesion['expira']).strftime('%H:%M:%S'),
    )
    return render(request, 'cowork/inicio.html', {'sesion': sesion})


class Error404ViewSet(HTMLViewSet):
    authentication_classes = []

    def retrieve(self, request, exception=None):
        """Devuelve un error 404 sin exponer detalles de la excepción."""
        return render(request, 'cowork/404.html', status=404)


class AutenticacionViewSet(HTMLViewSet):
    """Agrupa el acceso y conserva las protecciones de autenticación de Django."""

    def ingresar(self, request):
        # Usa registration/login.html, la plantilla que Django busca por defecto.
        return auth_views.LoginView.as_view()(request._request)

    def salir(self, request):
        return auth_views.LogoutView.as_view()(request._request)


def registro(request):
    """Registro público: crea la cuenta, inicia la sesión y redirige como el inicio de sesión."""
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            # El perfil de la plataforma (rol Miembro) se crea junto con la cuenta.
            Usuario.desde_cuenta(user)
            login(request, user)
            logger.info('Registro: se creó la cuenta "%s" con rol Miembro (%s).', user.get_username(), request.path)
            messages.success(request, 'Registro exitoso. ¡Bienvenido!')
            return redirect(settings.LOGIN_REDIRECT_URL)
        messages.error(request, 'No ha sido posible registrarte. Revisa los errores del formulario.')
    else:
        form = RegistroForm()
    return render(request, 'registration/registro.html', {'form': form})


class PantallaGestionViewSet(HTMLViewSet):
    permission_classes = [IsAuthenticated]
    permiso_lectura = 'ver_espacios'
    permisos_acciones = {}

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        permiso = self.permisos_acciones.get(self.action, self.permiso_lectura)
        request.actor = exigir_permiso(Usuario.desde_cuenta(request.user), permiso)

    def contexto_gestion(self, request, **extra):
        return {'actor': request.actor, 'es_admin': request.actor.rol == Usuario.Rol.ADMINISTRADOR, **extra}

    def confirmar_eliminacion(self, request, objeto, *, titulo, descripcion, volver, mensaje, volver_error=None):
        """GET muestra la confirmación; POST borra mediante eliminar(actor)."""
        if request.method != 'POST':
            return render(request, 'cowork/confirmar_accion.html', self.contexto_gestion(
                request, titulo=titulo, objeto=objeto, volver=volver, descripcion=descripcion,
            ))
        try:
            objeto.eliminar(request.actor)
        except ValidationError as error:
            messages.error(request, ' '.join(error.messages))
        except IntegrityError:
            messages.error(request, 'No se pudo eliminar: el registro tiene datos relacionados.')
        else:
            messages.success(request, mensaje)
            return redirect(volver)
        return redirect(volver_error or volver)


class UsuarioPantallaViewSet(PantallaGestionViewSet):
    permiso_lectura = 'gestionar_usuarios'

    def list(self, request):
        return render(request, 'cowork/usuarios.html', self.contexto_gestion(
            request, usuarios=Usuario.objects.select_related('cuenta').annotate(total_reservas=Count('reservas')),
        ))

    def crear(self, request):
        return self._formulario(request)

    def editar(self, request, pk=None):
        return self._formulario(request, pk)

    def _formulario(self, request, pk=None):
        usuario = get_object_or_404(Usuario, pk=pk) if pk else None
        form = UsuarioForm(request.POST if request.method == 'POST' else None, instance=usuario, actor=request.actor)
        if request.method == 'POST' and form.is_valid():
            try:
                form.save()
            except (ValidationError, IntegrityError) as error:
                agregar_errores(form, error)
            else:
                messages.success(request, 'Usuario guardado.')
                return redirect('usuarios')
        return render(request, 'cowork/formulario.html', self.contexto_gestion(
            request, form=form, titulo='Editar usuario' if pk else 'Crear usuario', volver='usuarios',
        ))

    def desactivar(self, request, pk=None):
        return self._cambiar_activo(
            request, pk, activo=False, titulo='Desactivar usuario',
            descripcion='El usuario pierde acceso. Sus reservas e historial se conservan.',
            mensaje='Usuario desactivado. Sus reservas y registros se conservan.',
        )

    def activar(self, request, pk=None):
        return self._cambiar_activo(
            request, pk, activo=True, titulo='Activar usuario', boton='btn-success',
            descripcion='El usuario recupera el acceso con su misma contraseña.',
            mensaje='Usuario activado. Puede volver a ingresar.',
        )

    def _cambiar_activo(self, request, pk, *, activo, titulo, descripcion, mensaje, boton='btn-danger'):
        """GET muestra la confirmación; POST activa o desactiva mediante guardar(actor)."""
        usuario = get_object_or_404(Usuario, pk=pk)
        if request.method == 'POST':
            cambiar = usuario.activar if activo else usuario.desactivar
            try:
                cambiar(request.actor)
            except ValidationError as error:
                messages.error(request, ' '.join(error.messages))
            else:
                messages.success(request, mensaje)
            return redirect('usuarios')
        return render(request, 'cowork/confirmar_accion.html', self.contexto_gestion(
            request, titulo=titulo, objeto=usuario, volver='usuarios', descripcion=descripcion, boton=boton,
        ))

    def eliminar(self, request, pk=None):
        return self.confirmar_eliminacion(
            request, get_object_or_404(Usuario, pk=pk), titulo='Eliminar usuario', volver='usuarios',
            descripcion='Se borran el perfil y su cuenta de acceso. Solo se pueden eliminar usuarios '
                        'sin reservas ni acciones registradas; en otro caso, desactívalo.',
            mensaje='Usuario eliminado.',
        )


class EspacioPantallaViewSet(PantallaGestionViewSet):
    permisos_acciones = {
        'crear': 'gestionar_espacios', 'editar': 'gestionar_espacios',
        'desactivar': 'gestionar_espacios', 'eliminar': 'gestionar_espacios',
    }

    def list(self, request):
        registros = Espacio.objects.select_related('sede', 'tipo').annotate(total_reservas=Count('reservas'))
        if request.actor.rol != Usuario.Rol.ADMINISTRADOR:
            registros = registros.filter(estado=Espacio.Estado.DISPONIBLE, sede__activa=True)
        return render(request, 'cowork/espacios.html', self.contexto_gestion(request, espacios=registros))

    def crear(self, request):
        return self._formulario(request)

    def editar(self, request, pk=None):
        return self._formulario(request, pk)

    def _formulario(self, request, pk=None):
        espacio = get_object_or_404(Espacio, pk=pk) if pk else None
        form = EspacioForm(request.POST if request.method == 'POST' else None, instance=espacio)
        if request.method == 'POST' and form.is_valid():
            try:
                espacio = form.save(commit=False)
                espacio.guardar(request.actor)
            except (ValidationError, IntegrityError) as error:
                agregar_errores(form, error)
            else:
                messages.success(request, 'Espacio guardado.')
                return redirect('espacios')
        return render(request, 'cowork/formulario.html', self.contexto_gestion(
            request, form=form, titulo='Editar espacio' if pk else 'Crear espacio', volver='espacios',
        ))

    def desactivar(self, request, pk=None):
        espacio = get_object_or_404(Espacio, pk=pk)
        if request.method == 'POST':
            espacio.cambiarEstado(Espacio.Estado.INACTIVO, request.actor)
            messages.success(request, 'Espacio inactivado. Las reservas existentes se conservan.')
            return redirect('espacios')
        return render(request, 'cowork/confirmar_accion.html', self.contexto_gestion(
            request, titulo='Inactivar espacio', objeto=espacio, volver='espacios',
            descripcion='El espacio deja de aceptar reservas. Las reservas existentes se conservan.',
        ))

    def eliminar(self, request, pk=None):
        return self.confirmar_eliminacion(
            request, get_object_or_404(Espacio, pk=pk), titulo='Eliminar espacio', volver='espacios',
            descripcion='Solo se pueden eliminar espacios sin reservas; en otro caso, inactívalo. '
                        'La auditoría conserva sus datos.',
            mensaje='Espacio eliminado.',
        )


class SedePantallaViewSet(PantallaGestionViewSet):
    permiso_lectura = 'gestionar_espacios'

    def list(self, request):
        return render(request, 'cowork/sedes.html', self.contexto_gestion(
            request, sedes=Sede.objects.annotate(total_espacios=Count('espacios')),
        ))

    def crear(self, request):
        return self._formulario(request)

    def editar(self, request, pk=None):
        return self._formulario(request, pk)

    def _formulario(self, request, pk=None):
        sede = get_object_or_404(Sede, pk=pk) if pk else None
        form = SedeForm(request.POST if request.method == 'POST' else None, instance=sede)
        if request.method == 'POST' and form.is_valid():
            try:
                form.save(commit=False).guardar(request.actor)
            except (ValidationError, IntegrityError) as error:
                agregar_errores(form, error)
            else:
                messages.success(request, 'Sede guardada.')
                return redirect('sedes')
        return render(request, 'cowork/formulario.html', self.contexto_gestion(
            request, form=form, titulo='Editar sede' if pk else 'Crear sede', volver='sedes',
        ))

    def desactivar(self, request, pk=None):
        sede = get_object_or_404(Sede, pk=pk)
        if request.method == 'POST':
            sede.desactivar(request.actor)
            messages.success(request, 'Sede desactivada. Sus espacios y reservas se conservan.')
            return redirect('sedes')
        return render(request, 'cowork/confirmar_accion.html', self.contexto_gestion(
            request, titulo='Desactivar sede', objeto=sede, volver='sedes',
            descripcion='Sus espacios dejan de aceptar reservas nuevas. Las reservas existentes se conservan.',
        ))

    def eliminar(self, request, pk=None):
        return self.confirmar_eliminacion(
            request, get_object_or_404(Sede, pk=pk), titulo='Eliminar sede', volver='sedes',
            descripcion='Solo se pueden eliminar sedes sin espacios; en otro caso, desactívala. '
                        'La auditoría conserva sus datos.',
            mensaje='Sede eliminada.',
        )


class TipoEspacioPantallaViewSet(PantallaGestionViewSet):
    permiso_lectura = 'gestionar_espacios'

    def list(self, request):
        return render(request, 'cowork/tipos_espacio.html', self.contexto_gestion(
            request, tipos=TipoEspacio.objects.annotate(total_espacios=Count('espacios')),
        ))

    def crear(self, request):
        return self._formulario(request)

    def editar(self, request, pk=None):
        return self._formulario(request, pk)

    def _formulario(self, request, pk=None):
        tipo = get_object_or_404(TipoEspacio, pk=pk) if pk else None
        form = TipoEspacioForm(request.POST if request.method == 'POST' else None, instance=tipo)
        if request.method == 'POST' and form.is_valid():
            try:
                form.save(commit=False).guardar(request.actor)
            except (ValidationError, IntegrityError) as error:
                agregar_errores(form, error)
            else:
                messages.success(request, 'Tipo de espacio guardado.')
                return redirect('tipos_espacio')
        return render(request, 'cowork/formulario.html', self.contexto_gestion(
            request, form=form, titulo='Editar tipo de espacio' if pk else 'Crear tipo de espacio',
            volver='tipos_espacio',
        ))

    def eliminar(self, request, pk=None):
        return self.confirmar_eliminacion(
            request, get_object_or_404(TipoEspacio, pk=pk), titulo='Eliminar tipo de espacio',
            volver='tipos_espacio', mensaje='Tipo de espacio eliminado.',
            descripcion='Solo se pueden eliminar tipos sin espacios asociados. La auditoría conserva sus datos.',
        )


class ReservaPantallaViewSet(PantallaGestionViewSet):
    permiso_lectura = 'ver_reservas'
    permisos_acciones = {
        'crear': 'crear_reserva', 'editar': 'editar_reserva',
        'cancelar': 'cancelar_reserva', 'confirmar': 'confirmar_reserva',
        'finalizar': 'finalizar_reserva', 'eliminar': 'eliminar_reserva',
    }

    def list(self, request):
        return render(request, 'cowork/reservas.html', self.contexto_gestion(
            request, reservas=ServicioReportes.buscarReservas({}, request.actor),
        ))

    def retrieve(self, request, pk=None):
        reserva = get_object_or_404(ServicioReportes.buscarReservas({}, request.actor), pk=pk)
        return render(request, 'cowork/reserva_detalle.html', self.contexto_gestion(
            request, reserva=reserva, historial=reserva.historial.select_related('responsable'),
        ))

    def crear(self, request):
        return self._formulario(request)

    def editar(self, request, pk=None):
        return self._formulario(request, pk)

    def _formulario(self, request, pk=None):
        reserva = get_object_or_404(ServicioReportes.buscarReservas({}, request.actor), pk=pk) if pk else None
        if reserva and reserva.estado != reserva.Estado.PENDIENTE:
            raise PermissionDenied('Solo se pueden editar reservas pendientes.')
        form = ReservaForm(request.POST if request.method == 'POST' else None, instance=reserva, actor=request.actor)
        if request.method == 'POST' and form.is_valid():
            try:
                reserva = form.save(commit=False)
                reserva.guardar(request.actor)
            except (ValidationError, IntegrityError) as error:
                agregar_errores(form, error)
            else:
                messages.success(request, 'Reserva guardada. Queda pendiente de confirmación.')
                return redirect('reserva_detalle', pk=reserva.pk)
        return render(request, 'cowork/formulario.html', self.contexto_gestion(
            request, form=form, titulo='Editar reserva' if pk else 'Crear reserva', volver='reservas',
        ))

    def cancelar(self, request, pk=None):
        reserva = get_object_or_404(ServicioReportes.buscarReservas({}, request.actor), pk=pk)
        form = CancelacionForm(request.POST if request.method == 'POST' else None)
        if request.method == 'POST' and form.is_valid():
            try:
                reserva.cancelar(request.actor, form.cleaned_data['motivo'])
            except ValidationError as error:
                agregar_errores(form, error)
            else:
                messages.success(request, 'Reserva cancelada.')
                return redirect('reserva_detalle', pk=pk)
        return render(request, 'cowork/formulario.html', self.contexto_gestion(
            request, form=form, titulo='Cancelar reserva', volver='reservas',
        ))

    def confirmar(self, request, pk=None):
        reserva = get_object_or_404(ServicioReportes.buscarReservas({}, request.actor), pk=pk)
        try:
            reserva.confirmar(request.actor)
        except ValidationError as error:
            messages.error(request, ' '.join(error.messages))
        else:
            messages.success(request, 'Reserva confirmada.')
        return redirect('reserva_detalle', pk=pk)

    def finalizar(self, request, pk=None):
        reserva = get_object_or_404(ServicioReportes.buscarReservas({}, request.actor), pk=pk)
        try:
            reserva.finalizar(request.actor)
        except ValidationError as error:
            messages.error(request, ' '.join(error.messages))
        else:
            messages.success(request, 'Reserva finalizada.')
        return redirect('reserva_detalle', pk=pk)

    def eliminar(self, request, pk=None):
        reserva = get_object_or_404(ServicioReportes.buscarReservas({}, request.actor), pk=pk)
        return self.confirmar_eliminacion(
            request, reserva, titulo='Eliminar reserva', volver='reservas',
            volver_error=reverse('reserva_detalle', args=[pk]),
            descripcion='Se borran la reserva y su historial de estados; la auditoría conserva sus datos. '
                        'Solo se pueden eliminar reservas pendientes o canceladas.',
            mensaje='Reserva eliminada.',
        )


class ReportePantallaViewSet(PantallaGestionViewSet):
    permiso_lectura = 'ver_reportes'

    def generar(self, request):
        # GET: generar un reporte no modifica datos, por lo que no requiere CSRF.
        form = ReporteForm(request.query_params or None)
        if form.is_valid():
            try:
                return respuesta_archivo(*form.generar(request.actor))
            except ValidationError as error:
                agregar_errores(form, error)
        return render(request, 'cowork/reportes.html', self.contexto_gestion(request, form=form))


# API de gestión de la base principal.


class PermisoGestion(BasePermission):
    message = 'No tienes permiso para realizar esta acción.'

    def has_permission(self, request, view):
        request.actor = Usuario.desde_cuenta(request.user)
        permiso = view.permisos_acciones.get(view.action, view.permiso_lectura)
        return request.actor.puedeRealizar(permiso)


class ReglasGestion:
    """Autenticación, permisos por acción y errores del dominio, comunes a los ViewSets de la API."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisoGestion]
    renderer_classes = [JSONRenderer, BrowsableAPIRenderer]
    # DefaultRouter genera <int:pk>, igual que las rutas de las pantallas.
    lookup_value_converter = 'int'
    permiso_lectura = 'ver_espacios'
    permisos_acciones = {}

    def handle_exception(self, exc):
        if isinstance(exc, ValidationError):
            errores = exc.message_dict if hasattr(exc, 'message_dict') else {'non_field_errors': exc.messages}
            errores = {'non_field_errors' if campo == '__all__' else campo: valor for campo, valor in errores.items()}
            exc = serializers.ValidationError(errores)
        elif isinstance(exc, IntegrityError):
            mensaje = (
                'No se pudo eliminar: el registro tiene datos relacionados.' if self.action == 'destroy'
                else 'No se pudo guardar: existe un registro con esos datos.'
            )
            exc = serializers.ValidationError({'non_field_errors': [mensaje]})
        return super().handle_exception(exc)

    def perform_destroy(self, instance):
        # DELETE borra mediante eliminar(actor), que valida y audita.
        instance.eliminar(self.request.actor)


CATALOGO_ACCIONES = {
    accion: 'gestionar_espacios'
    for accion in ('create', 'update', 'partial_update', 'desactivar', 'destroy')
}


class SedeViewSet(ReglasGestion, viewsets.ModelViewSet):
    queryset = Sede.objects.all()
    serializer_class = SedeGestionSerializer
    permisos_acciones = CATALOGO_ACCIONES

    def get_queryset(self):
        # drf-yasg llama a get_queryset sin usuario real para armar la documentación.
        if getattr(self, 'swagger_fake_view', False):
            return super().get_queryset().none()
        registros = super().get_queryset()
        if self.request.actor.rol != Usuario.Rol.ADMINISTRADOR:
            registros = registros.filter(activa=True)
        return registros

    @action(detail=True, methods=['post'])
    def desactivar(self, request, pk=None):
        sede = self.get_object()
        sede.desactivar(request.actor)
        return Response(self.get_serializer(sede).data)


class TipoEspacioViewSet(ReglasGestion, viewsets.ModelViewSet):
    queryset = TipoEspacio.objects.all()
    serializer_class = TipoEspacioGestionSerializer
    permisos_acciones = CATALOGO_ACCIONES


class UsuarioViewSet(ReglasGestion, viewsets.ModelViewSet):
    queryset = Usuario.objects.select_related('cuenta')
    serializer_class = UsuarioGestionSerializer
    permiso_lectura = 'gestionar_usuarios'

    @action(detail=True, methods=['post'])
    def desactivar(self, request, pk=None):
        usuario = self.get_object()
        usuario.desactivar(request.actor)
        return Response(self.get_serializer(usuario).data)

    @action(detail=True, methods=['post'])
    def activar(self, request, pk=None):
        usuario = self.get_object()
        usuario.activar(request.actor)
        return Response(self.get_serializer(usuario).data)


class EspacioViewSet(ReglasGestion, viewsets.ModelViewSet):
    queryset = Espacio.objects.select_related('sede', 'tipo')
    serializer_class = EspacioGestionSerializer
    permisos_acciones = {
        'create': 'gestionar_espacios', 'update': 'gestionar_espacios',
        'partial_update': 'gestionar_espacios', 'desactivar': 'gestionar_espacios',
        'destroy': 'gestionar_espacios',
    }

    def get_queryset(self):
        # drf-yasg llama a get_queryset sin usuario real para armar la documentación.
        if getattr(self, 'swagger_fake_view', False):
            return super().get_queryset().none()
        registros = super().get_queryset()
        if self.request.actor.rol != Usuario.Rol.ADMINISTRADOR:
            registros = registros.filter(estado=Espacio.Estado.DISPONIBLE, sede__activa=True)
        return registros

    @action(detail=True, methods=['post'])
    def desactivar(self, request, pk=None):
        espacio = self.get_object()
        espacio.cambiarEstado(Espacio.Estado.INACTIVO, request.actor)
        return Response(self.get_serializer(espacio).data)


class ReservaViewSet(ReglasGestion, viewsets.ModelViewSet):
    serializer_class = ReservaGestionSerializer
    permiso_lectura = 'ver_reservas'
    permisos_acciones = {
        'create': 'crear_reserva', 'update': 'editar_reserva',
        'partial_update': 'editar_reserva', 'cancelar': 'cancelar_reserva',
        'confirmar': 'confirmar_reserva', 'finalizar': 'finalizar_reserva',
        'destroy': 'eliminar_reserva',
    }

    def get_queryset(self):
        # drf-yasg llama a get_queryset sin usuario real para armar la documentación.
        if getattr(self, 'swagger_fake_view', False):
            return Reserva.objects.none()
        return ServicioReportes.buscarReservas({}, self.request.actor)

    @action(detail=True, methods=['post'], serializer_class=CancelacionSerializer)
    def cancelar(self, request, pk=None):
        reserva = self.get_object()
        parametros = self.get_serializer(data=request.data)
        parametros.is_valid(raise_exception=True)
        reserva.cancelar(request.actor, parametros.validated_data['motivo'])
        return Response(ReservaGestionSerializer(reserva, context=self.get_serializer_context()).data)

    @action(detail=True, methods=['post'])
    def confirmar(self, request, pk=None):
        reserva = self.get_object()
        reserva.confirmar(request.actor)
        return Response(self.get_serializer(reserva).data)

    @action(detail=True, methods=['post'])
    def finalizar(self, request, pk=None):
        reserva = self.get_object()
        reserva.finalizar(request.actor)
        return Response(self.get_serializer(reserva).data)


class HistorialEstadoReservaViewSet(ReglasGestion, viewsets.ReadOnlyModelViewSet):
    """Solo lectura: el historial lo escriben las acciones de la reserva."""

    queryset = HistorialEstadoReserva.objects.all()
    serializer_class = HistorialEstadoReservaSerializer
    permiso_lectura = 'ver_reservas'

    def get_queryset(self):
        # drf-yasg llama a get_queryset sin usuario real para armar la documentación.
        if getattr(self, 'swagger_fake_view', False):
            return super().get_queryset().none()
        registros = super().get_queryset()
        if self.request.actor.rol != Usuario.Rol.ADMINISTRADOR:
            registros = registros.filter(reserva__usuario=self.request.actor)
        return registros


class EventoAuditoriaViewSet(ReglasGestion, viewsets.ReadOnlyModelViewSet):
    """Solo lectura: la auditoría la escriben guardar(actor) y eliminar(actor)."""

    queryset = EventoAuditoria.objects.all()
    serializer_class = EventoAuditoriaSerializer
    permiso_lectura = 'ver_auditoria'


class ReporteViewSet(ReglasGestion, viewsets.GenericViewSet):
    """GET /cowork/reportes/?tipo=...&formato=... descarga un PDF o un Excel."""

    permiso_lectura = 'ver_reportes'

    # No usa serializer (responde un archivo): los parámetros se documentan a mano para Swagger y ReDoc.
    @swagger_auto_schema(
        operation_summary='Descargar un reporte en PDF o Excel',
        manual_parameters=[
            openapi.Parameter(
                'tipo', openapi.IN_QUERY, type=openapi.TYPE_STRING, required=True,
                enum=[valor for valor, _ in ReporteForm.base_fields['tipo'].choices],
            ),
            openapi.Parameter(
                'formato', openapi.IN_QUERY, type=openapi.TYPE_STRING, required=True,
                enum=[valor for valor, _ in ReporteForm.base_fields['formato'].choices],
            ),
            openapi.Parameter('desde', openapi.IN_QUERY, type=openapi.TYPE_STRING, format=openapi.FORMAT_DATE),
            openapi.Parameter(
                'hasta', openapi.IN_QUERY, type=openapi.TYPE_STRING, format=openapi.FORMAT_DATE,
                description='Fecha final, incluida.',
            ),
            openapi.Parameter(
                'usuario', openapi.IN_QUERY, type=openapi.TYPE_INTEGER,
                description='ID del usuario. Solo para el detalle de reservas.',
            ),
            openapi.Parameter(
                'espacio', openapi.IN_QUERY, type=openapi.TYPE_INTEGER,
                description='ID del espacio. Solo para el detalle de reservas.',
            ),
            openapi.Parameter(
                'estado', openapi.IN_QUERY, type=openapi.TYPE_STRING,
                enum=[valor for valor, _ in Reserva.Estado.choices],
                description='Solo para el detalle de reservas.',
            ),
        ],
        responses={
            200: openapi.Response('Archivo PDF o Excel', schema=openapi.Schema(type=openapi.TYPE_FILE)),
            400: 'Parámetros inválidos.',
            403: 'Sin permiso para ver reportes.',
        },
        produces=['application/pdf', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'],
    )
    def list(self, request):
        form = ReporteForm(request.query_params)
        if not form.is_valid():
            raise serializers.ValidationError({
                'non_field_errors' if campo == '__all__' else campo: list(mensajes)
                for campo, mensajes in form.errors.items()
            })
        return respuesta_archivo(*form.generar(request.actor))


# API de consulta a la base MySQL mediante SQLAlchemy.


class EsAdministradorCowork(BasePermission):
    message = 'Solo los administradores activos pueden consultar la base MySQL.'

    def has_permission(self, request, view):
        actor = Usuario.desde_cuenta(request.user)
        return actor.puedeRealizar('ver_reportes')


class MySQLNoDisponible(APIException):
    status_code = 503
    default_detail = 'MySQL no está disponible. Revisa la configuración, el servicio y las migraciones.'
    default_code = 'mysql_no_disponible'


class ConsultaMySQLViewSet(viewsets.ViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, EsAdministradorCowork]
    renderer_classes = [JSONRenderer]
    http_method_names = ['get', 'head', 'options']
    lookup_value_converter = 'int'
    modelo = None
    serializer_class = None
    relaciones = ()

    def list(self, request):
        return self._consultar(request)

    def retrieve(self, request, pk=None):
        return self._consultar(request, pk)

    def _consultar(self, request, pk=None):
        parametros = PaginacionSerializer(data=request.query_params)
        parametros.is_valid(raise_exception=True)
        try:
            with sesion_mysql() as sesion:
                consulta = select(self.modelo).options(*self.relaciones)
                if pk is not None:
                    objeto = sesion.scalar(consulta.where(self.modelo.id == pk))
                    if objeto is None:
                        raise NotFound('No se encontró el registro en MySQL.')
                    return Response(self.serializer_class(objeto).data)
                limite = parametros.validated_data['limit']
                offset = parametros.validated_data['offset']
                total = sesion.scalar(select(func.count()).select_from(self.modelo))
                objetos = sesion.scalars(
                    consulta.order_by(self.modelo.id).limit(limite).offset(offset)
                ).all()
                return Response({
                    'count': total, 'limit': limite, 'offset': offset,
                    'results': self.serializer_class(objetos, many=True).data,
                })
        except (ImproperlyConfigured, SQLAlchemyError) as error:
            # Las excepciones del driver pueden contener SQL y credenciales.
            logger.warning('Consulta MySQL fallida (%s).', type(error).__name__)
            raise MySQLNoDisponible() from error


class SedeMySQLViewSet(ConsultaMySQLViewSet):
    modelo = SedeSQL
    serializer_class = SedeSerializer


class TipoEspacioMySQLViewSet(ConsultaMySQLViewSet):
    modelo = TipoEspacioSQL
    serializer_class = TipoEspacioSerializer


class UsuarioMySQLViewSet(ConsultaMySQLViewSet):
    modelo = UsuarioSQL
    serializer_class = UsuarioSerializer


class EspacioMySQLViewSet(ConsultaMySQLViewSet):
    modelo = EspacioSQL
    serializer_class = EspacioSerializer
    relaciones = (joinedload(EspacioSQL.sede), joinedload(EspacioSQL.tipo))


class ReservaMySQLViewSet(ConsultaMySQLViewSet):
    modelo = ReservaSQL
    serializer_class = ReservaSerializer
    relaciones = (
        joinedload(ReservaSQL.usuario),
        joinedload(ReservaSQL.espacio).joinedload(EspacioSQL.sede),
        joinedload(ReservaSQL.espacio).joinedload(EspacioSQL.tipo),
    )


# CRUD manual con las vistas genéricas de Django: ListView, CreateView, UpdateView,
# DetailView y DeleteView, más el cambio de estado (eliminado lógico).


class GestionCRUDMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Exige iniciar sesión (LoginRequiredMixin) y el permiso de Django de la operación
    (PermissionRequiredMixin: view, add, change o delete del modelo).

    Sin sesión, redirige a /login/; con sesión pero sin permiso, responde 403 (cowork/403.html).
    Después deja el actor (perfil) para aplicar las reglas del negocio, guardar y auditar.
    """

    permiso = 'gestionar_espacios'

    @cached_property
    def actor(self):
        return exigir_permiso(Usuario.desde_cuenta(self.request.user), self.permiso)

    def get_context_data(self, **kwargs):
        kwargs.setdefault('actor', self.actor)
        kwargs.setdefault('es_admin', self.actor.rol == Usuario.Rol.ADMINISTRADOR)
        return super().get_context_data(**kwargs)

    def registrar(self, accion, pk=None):
        """Deja en el registro del servidor quién hizo qué, sobre qué registro y desde qué URL."""
        logger.info(
            'CRUD: "%s" %s %s #%s (%s %s)', self.request.user.get_username(), accion,
            self.object._meta.model_name, pk or self.object.pk, self.request.method, self.request.path,
        )


class FormularioCRUDMixin(GestionCRUDMixin):
    """CreateView y UpdateView guardan con guardar(actor): mismas reglas y auditoría que la API."""

    template_name = 'cowork/formulario_crud.html'
    titulo = ''
    mensaje = 'Registro guardado.'
    formulario_con_actor = False

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        if self.formulario_con_actor:
            kwargs['actor'] = self.actor
        return kwargs

    def get_context_data(self, **kwargs):
        return super().get_context_data(titulo=self.titulo, volver=self.success_url, **kwargs)

    def guardar(self, form):
        objeto = form.save(commit=False)
        objeto.guardar(self.actor)
        return objeto

    def form_valid(self, form):
        try:
            self.object = self.guardar(form)
        except (ValidationError, IntegrityError) as error:
            agregar_errores(form, error)
            return self.form_invalid(form)
        self.registrar('guardó')
        messages.success(self.request, self.mensaje)
        return redirect(self.get_success_url())


class CambiarEstadoMixin(FormularioCRUDMixin):
    """UpdateView que solo recibe POST con el campo de estado y vuelve al listado."""

    http_method_names = ['post']
    mensaje = 'Estado actualizado.'

    def form_invalid(self, form):
        errores = [mensaje for lista in form.errors.values() for mensaje in lista]
        messages.error(self.request, ' '.join(errores) or 'No fue posible cambiar el estado del registro.')
        return redirect(self.success_url)


class EliminarCRUDMixin(GestionCRUDMixin):
    """DeleteView borra con eliminar(actor); si una regla lo impide, muestra el motivo."""

    template_name = 'cowork/eliminar_crud.html'
    titulo = ''
    descripcion = ''
    mensaje = 'Registro eliminado.'

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            titulo=self.titulo, descripcion=self.descripcion, volver=self.success_url, **kwargs,
        )

    def form_valid(self, form):
        try:
            pk = self.object.pk
            self.object.eliminar(self.actor)
        except ValidationError as error:
            logger.warning(
                'CRUD: se rechazó eliminar %s #%s: %s', self.object._meta.model_name, self.object.pk,
                ' '.join(error.messages),
            )
            messages.error(self.request, ' '.join(error.messages))
        except IntegrityError:
            messages.error(self.request, 'No se pudo eliminar: el registro tiene datos relacionados.')
        else:
            self.registrar('eliminó', pk)
            messages.success(self.request, self.mensaje)
        return redirect(self.success_url)


# Sedes


class SedeListView(GestionCRUDMixin, ListView):
    permission_required = 'cowork.view_sede'
    queryset = Sede.objects.annotate(total_espacios=Count('espacios'))
    template_name = 'cowork/lista_sedes.html'


class SedeCreateView(FormularioCRUDMixin, CreateView):
    permission_required = 'cowork.add_sede'
    model = Sede
    form_class = SedeForm
    success_url = reverse_lazy('listado_sedes')
    titulo = 'Crear sede'
    mensaje = 'Sede guardada.'


class SedeUpdateView(FormularioCRUDMixin, UpdateView):
    permission_required = 'cowork.change_sede'
    model = Sede
    form_class = SedeForm
    success_url = reverse_lazy('listado_sedes')
    titulo = 'Editar sede'
    mensaje = 'Sede guardada.'


class SedeDetailView(GestionCRUDMixin, DetailView):
    permission_required = 'cowork.view_sede'
    queryset = Sede.objects.annotate(total_espacios=Count('espacios'))
    template_name = 'cowork/detalle_sede.html'
    context_object_name = 'sede'


class SedeCambiarEstadoView(CambiarEstadoMixin, UpdateView):
    permission_required = 'cowork.change_sede'
    model = Sede
    form_class = CambiarEstadoSedeForm
    success_url = reverse_lazy('listado_sedes')


class SedeDeleteView(EliminarCRUDMixin, DeleteView):
    permission_required = 'cowork.delete_sede'
    model = Sede
    success_url = reverse_lazy('listado_sedes')
    titulo = 'Eliminar sede'
    descripcion = 'Solo se pueden eliminar sedes sin espacios; en otro caso, deshabilítala.'
    mensaje = 'Sede eliminada.'


# Tipos de espacio


class TipoEspacioListView(GestionCRUDMixin, ListView):
    permission_required = 'cowork.view_tipoespacio'
    queryset = TipoEspacio.objects.annotate(total_espacios=Count('espacios'))
    template_name = 'cowork/lista_tipos_espacio.html'


class TipoEspacioCreateView(FormularioCRUDMixin, CreateView):
    permission_required = 'cowork.add_tipoespacio'
    model = TipoEspacio
    form_class = TipoEspacioForm
    success_url = reverse_lazy('listado_tipos_espacio')
    titulo = 'Crear tipo de espacio'
    mensaje = 'Tipo de espacio guardado.'


class TipoEspacioUpdateView(FormularioCRUDMixin, UpdateView):
    permission_required = 'cowork.change_tipoespacio'
    model = TipoEspacio
    form_class = TipoEspacioForm
    success_url = reverse_lazy('listado_tipos_espacio')
    titulo = 'Editar tipo de espacio'
    mensaje = 'Tipo de espacio guardado.'


class TipoEspacioDetailView(GestionCRUDMixin, DetailView):
    permission_required = 'cowork.view_tipoespacio'
    queryset = TipoEspacio.objects.annotate(total_espacios=Count('espacios'))
    template_name = 'cowork/detalle_tipo_espacio.html'
    context_object_name = 'tipo'


class TipoEspacioDeleteView(EliminarCRUDMixin, DeleteView):
    permission_required = 'cowork.delete_tipoespacio'
    model = TipoEspacio
    success_url = reverse_lazy('listado_tipos_espacio')
    titulo = 'Eliminar tipo de espacio'
    descripcion = 'Solo se pueden eliminar tipos sin espacios asociados.'
    mensaje = 'Tipo de espacio eliminado.'


# Espacios


class EspaciosVisiblesMixin(GestionCRUDMixin):
    """Los miembros solo ven espacios disponibles de sedes activas."""

    permiso = 'ver_espacios'

    def get_queryset(self):
        espacios = Espacio.objects.select_related('sede', 'tipo').annotate(total_reservas=Count('reservas'))
        if self.actor.rol != Usuario.Rol.ADMINISTRADOR:
            espacios = espacios.filter(estado=Espacio.Estado.DISPONIBLE, sede__activa=True)
        return espacios


class EspacioListView(EspaciosVisiblesMixin, ListView):
    permission_required = 'cowork.view_espacio'
    template_name = 'cowork/lista_espacios.html'


class EspacioCreateView(FormularioCRUDMixin, CreateView):
    permission_required = 'cowork.add_espacio'
    model = Espacio
    form_class = EspacioForm
    success_url = reverse_lazy('listado_espacios')
    titulo = 'Crear espacio'
    mensaje = 'Espacio guardado.'


class SalaCreateView(EspacioCreateView):
    """Crea salas reservables con SalaForm: solo tipos «Sala…» y sedes activas."""

    form_class = SalaForm
    titulo = 'Crear sala'
    mensaje = 'Sala guardada. Queda disponible para reservas.'


class EspacioUpdateView(FormularioCRUDMixin, UpdateView):
    permission_required = 'cowork.change_espacio'
    model = Espacio
    form_class = EspacioForm
    success_url = reverse_lazy('listado_espacios')
    titulo = 'Editar espacio'
    mensaje = 'Espacio guardado.'


class EspacioDetailView(EspaciosVisiblesMixin, DetailView):
    permission_required = 'cowork.view_espacio'
    template_name = 'cowork/detalle_espacio.html'
    context_object_name = 'espacio'


class EspacioCambiarEstadoView(CambiarEstadoMixin, UpdateView):
    permission_required = 'cowork.change_espacio'
    model = Espacio
    form_class = CambiarEstadoEspacioForm
    success_url = reverse_lazy('listado_espacios')


class EspacioDeleteView(EliminarCRUDMixin, DeleteView):
    permission_required = 'cowork.delete_espacio'
    model = Espacio
    success_url = reverse_lazy('listado_espacios')
    titulo = 'Eliminar espacio'
    descripcion = 'Solo se pueden eliminar espacios sin reservas; en otro caso, inactívalo.'
    mensaje = 'Espacio eliminado.'


# Reservas: cada miembro ve y gestiona las suyas; la administración, todas.


class ReservaCRUDMixin(GestionCRUDMixin):
    permiso = 'ver_reservas'

    def get_queryset(self):
        return ServicioReportes.buscarReservas({}, self.actor)


class ReservaListView(ReservaCRUDMixin, ListView):
    permission_required = 'cowork.view_reserva'
    template_name = 'cowork/lista_reservas.html'

    def get_queryset(self):
        return super().get_queryset().order_by('inicio')


class ReservaCreateView(FormularioCRUDMixin, CreateView):
    permission_required = 'cowork.add_reserva'
    permiso = 'crear_reserva'
    model = Reserva
    form_class = ReservaForm
    formulario_con_actor = True
    success_url = reverse_lazy('listado_reservas')
    titulo = 'Crear reserva'
    mensaje = 'Reserva guardada. Queda pendiente de confirmación.'


class ReservaUpdateView(ReservaCRUDMixin, FormularioCRUDMixin, UpdateView):
    permission_required = 'cowork.change_reserva'
    permiso = 'editar_reserva'
    form_class = ReservaForm
    formulario_con_actor = True
    success_url = reverse_lazy('listado_reservas')
    titulo = 'Editar reserva'
    mensaje = 'Reserva guardada. Queda pendiente de confirmación.'

    def get_object(self, queryset=None):
        reserva = super().get_object(queryset)
        if reserva.estado != Reserva.Estado.PENDIENTE:
            raise PermissionDenied('Solo se pueden editar reservas pendientes.')
        return reserva


class ReservaDetailView(ReservaCRUDMixin, DetailView):
    permission_required = 'cowork.view_reserva'
    template_name = 'cowork/detalle_reserva.html'
    context_object_name = 'reserva'

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            historial=self.object.historial.select_related('responsable'), **kwargs,
        )


class ReservaDeleteView(ReservaCRUDMixin, EliminarCRUDMixin, DeleteView):
    permission_required = 'cowork.delete_reserva'
    permiso = 'eliminar_reserva'
    success_url = reverse_lazy('listado_reservas')
    titulo = 'Eliminar reserva'
    descripcion = 'Se borran la reserva y su historial de estados. Solo se pueden eliminar reservas pendientes o canceladas.'
    mensaje = 'Reserva eliminada.'


# Usuarios


class UsuarioListView(GestionCRUDMixin, ListView):
    permission_required = 'cowork.view_usuario'
    permiso = 'gestionar_usuarios'
    queryset = Usuario.objects.select_related('cuenta').annotate(total_reservas=Count('reservas'))
    template_name = 'cowork/lista_usuarios.html'
    ordering = ['apellido', 'nombre']


class UsuarioFormularioMixin(FormularioCRUDMixin):
    permiso = 'gestionar_usuarios'
    model = Usuario
    form_class = UsuarioForm
    formulario_con_actor = True
    success_url = reverse_lazy('listado_usuarios')
    mensaje = 'Usuario guardado.'

    def guardar(self, form):
        # UsuarioForm crea la cuenta de acceso y guarda el perfil juntos.
        return form.save()


class UsuarioCreateView(UsuarioFormularioMixin, CreateView):
    permission_required = 'cowork.add_usuario'
    titulo = 'Crear usuario'


class UsuarioUpdateView(UsuarioFormularioMixin, UpdateView):
    permission_required = 'cowork.change_usuario'
    titulo = 'Editar usuario'


class UsuarioDetailView(GestionCRUDMixin, DetailView):
    permission_required = 'cowork.view_usuario'
    permiso = 'gestionar_usuarios'
    queryset = Usuario.objects.select_related('cuenta').annotate(total_reservas=Count('reservas'))
    template_name = 'cowork/detalle_usuario.html'
    context_object_name = 'usuario'


class UsuarioCambiarEstadoView(CambiarEstadoMixin, UpdateView):
    permission_required = 'cowork.change_usuario'
    permiso = 'gestionar_usuarios'
    model = Usuario
    form_class = CambiarEstadoUsuarioForm
    success_url = reverse_lazy('listado_usuarios')


class UsuarioDeleteView(EliminarCRUDMixin, DeleteView):
    permission_required = 'cowork.delete_usuario'
    permiso = 'gestionar_usuarios'
    model = Usuario
    success_url = reverse_lazy('listado_usuarios')
    titulo = 'Eliminar usuario'
    descripcion = (
        'Se borran el perfil y su cuenta de acceso. Solo se pueden eliminar usuarios sin reservas '
        'ni acciones registradas; en otro caso, deshabilítalo.'
    )
    mensaje = 'Usuario eliminado.'


# Grupos y permisos de Django (auth.Group): CRUD con LoginRequiredMixin y PermissionRequiredMixin.


class GrupoBaseMixin(GestionCRUDMixin):
    """LoginRequiredMixin + PermissionRequiredMixin (vía GestionCRUDMixin) con model = Group."""

    model = Group
    permiso = 'gestionar_usuarios'
    success_url = reverse_lazy('listado_grupos')

    def get_queryset(self):
        return Group.objects.annotate(
            total_usuarios=Count('user', distinct=True), total_permisos=Count('permissions', distinct=True),
        ).order_by('name')


class ListadoGrupos(GrupoBaseMixin, ListView):
    permission_required = 'auth.view_group'
    template_name = 'cowork/grupo/lista_grupos.html'


class DetalleGrupo(GrupoBaseMixin, DetailView):
    permission_required = 'auth.view_group'
    template_name = 'cowork/grupo/detalle_grupo.html'
    context_object_name = 'grupo'

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            permisos=self.object.permissions.select_related('content_type').order_by('content_type__model', 'codename'),
            usuarios=self.object.user_set.select_related('perfil_cowork').order_by('username'),
            es_del_sistema=self.object.name in GRUPOS_DEL_SISTEMA,
            **kwargs,
        )


class FormularioGrupoMixin(GrupoBaseMixin):
    form_class = FormularioGrupo
    template_name = 'cowork/grupo/formulario_grupo.html'
    titulo = ''
    mensaje = 'Grupo guardado.'

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), 'actor': self.actor}

    def get_context_data(self, **kwargs):
        return super().get_context_data(titulo=self.titulo, volver=self.success_url, **kwargs)

    def form_valid(self, form):
        respuesta = super().form_valid(form)  # FormularioGrupo.save() guarda permisos y usuarios.
        self.registrar('guardó')
        logger.info(
            'Permisos: el grupo "%s" quedó con %s permisos y %s usuarios.', self.object.name,
            self.object.permissions.count(), self.object.user_set.count(),
        )
        messages.success(self.request, self.mensaje)
        return respuesta


class CrearGrupo(FormularioGrupoMixin, CreateView):
    permission_required = 'auth.add_group'
    titulo = 'Crear grupo'


class ActualizarGrupo(FormularioGrupoMixin, UpdateView):
    permission_required = 'auth.change_group'
    titulo = 'Editar grupo'


class EliminarGrupo(GrupoBaseMixin, DeleteView):
    permission_required = 'auth.delete_group'
    template_name = 'cowork/grupo/eliminar_grupo.html'
    context_object_name = 'grupo'

    def form_valid(self, form):
        if self.object.name in GRUPOS_DEL_SISTEMA:
            messages.error(self.request, f'El grupo «{self.object.name}» es del sistema y no se puede eliminar.')
            logger.warning('CRUD: se rechazó eliminar el grupo del sistema "%s".', self.object.name)
            return redirect(self.success_url)
        pk = self.object.pk
        self.object.delete()
        self.registrar('eliminó', pk)
        messages.success(self.request, 'Grupo eliminado.')
        return redirect(self.success_url)


def error_403(request, exception=None):
    """handler403: página de acceso denegado (PermissionRequiredMixin, permission_required, PermissionDenied)."""
    motivo = str(exception) if exception and str(exception) else 'No tienes permiso para acceder a esta página.'
    logger.warning(
        'Permisos: acceso denegado a "%s" en %s %s: %s', request.user.get_username() or 'anónimo',
        request.method, request.path, motivo,
    )
    return render(request, 'cowork/403.html', {'motivo': motivo}, status=403)
