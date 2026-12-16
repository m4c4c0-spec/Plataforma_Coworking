"""Envía un correo de prueba al contacto de la documentación de la API (Swagger y ReDoc)."""

from django.conf import settings
from django.core import mail
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.utils import timezone

ASUNTO = 'Prueba del contacto de la API - Plataforma Coworking'


class Command(BaseCommand):
    help = 'Envía un correo de prueba al contacto que muestran Swagger y ReDoc (API_CONTACTO_CORREO).'

    def add_arguments(self, parser):
        parser.add_argument('--para', help='Otro destinatario. Por defecto, API_CONTACTO_CORREO.')

    def handle(self, *args, **opciones):
        destino = opciones['para'] or settings.API_CONTACTO_CORREO
        try:
            validate_email(destino)
        except ValidationError as error:
            raise CommandError(f'Correo de destino inválido: {destino}') from error

        cuerpo = (
            f'Hola {settings.API_CONTACTO_NOMBRE}:\n\n'
            'Este correo confirma que el contacto publicado en la documentación de la API '
            '(Swagger en /swagger/ y ReDoc en /redoc/) recibe mensajes.\n\n'
            f'Enviado: {timezone.localtime():%d/%m/%Y %H:%M:%S}\n'
            f'Remitente: {settings.DEFAULT_FROM_EMAIL}\n'
        )
        try:
            enviados = mail.send_mail(ASUNTO, cuerpo, settings.DEFAULT_FROM_EMAIL, [destino])
        except Exception as error:  # SMTP: autenticación, red, TLS...
            # No se muestra el detalle completo: puede incluir datos del servidor de correo.
            raise CommandError(f'No se pudo enviar el correo ({type(error).__name__}): revisa EMAIL_* en .env.') from error
        if enviados != 1:
            raise CommandError('El servidor de correo no aceptó el mensaje.')

        backend = settings.MAILERS['default']['BACKEND'].rsplit('.', 2)[-2]
        if backend == 'console':
            self.stdout.write(self.style.WARNING(
                'Sin EMAIL_HOST_USER en .env: el correo se mostró arriba en la consola, no se envió. '
                'Configura EMAIL_* en .env para recibirlo.'
            ))
        else:
            self.stdout.write(self.style.SUCCESS(f'Correo de prueba enviado a {destino}. Revisa tu bandeja de entrada.'))
