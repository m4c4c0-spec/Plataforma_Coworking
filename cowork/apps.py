import logging

from django.apps import AppConfig

logger = logging.getLogger(__name__)


def registrar_ingreso(sender, request, user, **kwargs):
    logger.info('Sesión: "%s" inició sesión.', user.get_username())
    if request is None:
        return
    from django.utils import timezone

    # Datos propios en la sesión de Django (se guardan en la tabla django_session).
    nombre = user.get_short_name() or user.get_username()
    request.session['mensaje_bienvenida'] = f'¡Bienvenido, {nombre}!'
    request.session['inicio_sesion'] = timezone.now().isoformat()
    request.session['visitas_inicio'] = 0


def registrar_salida(sender, request, user, **kwargs):
    if user is not None:
        logger.info('Sesión: "%s" cerró sesión.', user.get_username())


def registrar_ingreso_fallido(sender, credentials, **kwargs):
    logger.warning('Sesión: intento fallido de ingreso con el usuario "%s".', credentials.get('username', ''))


class CoworkConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cowork'

    def ready(self):
        # Registros del servidor para los eventos de autenticación de Django.
        from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed

        user_logged_in.connect(registrar_ingreso, dispatch_uid='cowork_ingreso')
        user_logged_out.connect(registrar_salida, dispatch_uid='cowork_salida')
        user_login_failed.connect(registrar_ingreso_fallido, dispatch_uid='cowork_ingreso_fallido')

        # Grupos y permisos de Django sincronizados con el rol del perfil (ver cowork/grupos.py).
        from django.contrib.auth import get_user_model
        from django.db.models.signals import m2m_changed, post_migrate, post_save

        from . import grupos

        post_migrate.connect(grupos.crear_grupos_tras_migrar, sender=self, dispatch_uid='cowork_grupos')
        # Sin sender: también cubre los modelos proxy de Usuario (por ejemplo, Administrador).
        post_save.connect(grupos.usuario_guardado, dispatch_uid='cowork_grupo_por_rol')
        m2m_changed.connect(
            grupos.grupos_de_cuenta_cambiados, sender=get_user_model().groups.through,
            dispatch_uid='cowork_rol_por_grupo',
        )
