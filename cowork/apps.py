import logging

from django.apps import AppConfig

logger = logging.getLogger(__name__)


def registrar_ingreso(sender, request, user, **kwargs):
    logger.info('Sesión: "%s" inició sesión.', user.get_username())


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
