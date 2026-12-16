"""Documentación automática de la API con drf-yasg: Swagger UI, ReDoc y esquema OpenAPI."""

import re

from django.contrib.staticfiles import finders
from io import StringIO

from django.conf import settings
from django.core import mail
from django.core.management import CommandError, call_command
from django.core.validators import validate_email
from django.test import override_settings
from django.urls import reverse
from swagger_spec_validator.validator20 import validate_spec

from .test_gestion import DatosCoworkTests


class DocumentacionAPITests(DatosCoworkTests):
    def esquema(self):
        respuesta = self.client.get(reverse('schema-json', kwargs={'format': '.json'}))
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.json()

    def test_swagger_y_redoc_responden_sin_iniciar_sesion(self):
        for nombre in ('schema-swagger-ui', 'schema-redoc'):
            with self.subTest(vista=nombre):
                respuesta = self.client.get(reverse(nombre))
                self.assertEqual(respuesta.status_code, 200)
                self.assertIn('API Plataforma Coworking', respuesta.content.decode())

    def test_las_paginas_solo_cargan_scripts_propios_compatibles_con_la_csp(self):
        for nombre in ('schema-swagger-ui', 'schema-redoc'):
            respuesta = self.client.get(reverse(nombre))
            html = respuesta.content.decode()
            with self.subTest(vista=nombre):
                self.assertIn("script-src 'self'", respuesta.headers['Content-Security-Policy'])
                for etiqueta in re.findall(r'<script\b[^>]*>', html):
                    # Los bloques JSON no se ejecutan; el resto debe venir de /static/ del propio sitio.
                    if 'application/json' in etiqueta:
                        continue
                    origen = re.search(r'src="([^"]+)"', etiqueta).group(1)
                    self.assertTrue(origen.startswith('/static/drf-yasg/'), origen)
                    self.assertIsNotNone(finders.find(origen.removeprefix('/static/')))

    def test_el_esquema_es_openapi_valido_y_en_yaml_tambien(self):
        validate_spec(self.esquema())
        respuesta = self.client.get(reverse('schema-json', kwargs={'format': '.yaml'}))
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(b'swagger:', respuesta.content)

    def test_documenta_solo_la_api_rest_agrupada_por_recurso(self):
        esquema = self.esquema()
        rutas = esquema['paths']
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                self.assertTrue(ruta.startswith(('/cowork/', '/api/mysql/')))
                self.assertNotIn('{format}', ruta)
        self.assertEqual({'get', 'post'}, set(rutas['/cowork/sedes/']) - {'parameters'})
        self.assertEqual({'get', 'put', 'patch', 'delete'}, set(rutas['/cowork/reservas/{id}/']) - {'parameters'})
        self.assertIn('post', rutas['/cowork/reservas/{id}/cancelar/'])
        self.assertIn('/api/mysql/sedes/', rutas)
        self.assertEqual(rutas['/cowork/sedes/']['get']['tags'], ['sedes'])
        self.assertEqual(rutas['/api/mysql/sedes/']['get']['tags'], ['MySQL (SQLAlchemy) · sedes'])

    def test_el_reporte_documenta_sus_parametros_y_el_campo_privado_aparece(self):
        esquema = self.esquema()
        parametros = {p['name']: p for p in esquema['paths']['/cowork/reportes/']['get']['parameters']}
        self.assertTrue(parametros['tipo']['required'])
        self.assertEqual(parametros['formato']['enum'], ['pdf', 'xlsx'])
        # Sin usuario real se documentan todos los campos del espacio, también los de administración.
        self.assertIn('observaciones_privadas', esquema['definitions']['EspacioGestion']['properties'])

    def test_la_api_sigue_ocultando_el_campo_privado_a_los_clientes(self):
        self.client.force_login(self.miembro.cuenta)
        respuesta = self.client.get(f'/cowork/espacios/{self.espacio.pk}/', HTTP_ACCEPT='application/json')
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn('observaciones_privadas', respuesta.json())

    def test_el_contacto_de_la_api_tiene_un_correo_valido_en_json_y_yaml(self):
        validate_email(settings.API_CONTACTO_CORREO)
        contacto = self.esquema()['info']['contact']
        self.assertEqual(contacto, {'name': settings.API_CONTACTO_NOMBRE, 'email': settings.API_CONTACTO_CORREO})
        yaml = self.client.get(reverse('schema-json', kwargs={'format': '.yaml'})).content.decode()
        self.assertIn(f'email: {settings.API_CONTACTO_CORREO}', yaml)

    def test_swagger_y_redoc_reciben_el_contacto_en_el_esquema_que_cargan(self):
        # Swagger UI y ReDoc piden su propia URL con ?format=openapi y dibujan el enlace mailto:
        # a partir de info.contact de esa respuesta.
        for nombre in ('schema-swagger-ui', 'schema-redoc'):
            with self.subTest(vista=nombre):
                respuesta = self.client.get(reverse(nombre), {'format': 'openapi'})
                self.assertEqual(respuesta.status_code, 200)
                self.assertEqual(respuesta.json()['info']['contact']['email'], settings.API_CONTACTO_CORREO)


class CorreoContactoAPITests(DatosCoworkTests):
    """manage.py probar_contacto_api envía un correo al contacto publicado en Swagger y ReDoc."""

    def test_envia_el_correo_de_prueba_al_contacto_de_la_api(self):
        salida = StringIO()
        call_command('probar_contacto_api', stdout=salida)
        self.assertEqual(len(mail.outbox), 1)
        correo = mail.outbox[0]
        self.assertEqual(correo.to, [settings.API_CONTACTO_CORREO])
        self.assertEqual(correo.from_email, settings.DEFAULT_FROM_EMAIL)
        self.assertIn('Plataforma Coworking', correo.subject)
        self.assertIn('/swagger/', correo.body)
        self.assertIn(settings.API_CONTACTO_NOMBRE, correo.body)
        self.assertIn(settings.API_CONTACTO_CORREO, salida.getvalue())

    def test_el_correo_que_documenta_la_api_es_el_mismo_que_recibe_la_prueba(self):
        call_command('probar_contacto_api', stdout=StringIO())
        esquema = self.client.get(reverse('schema-json', kwargs={'format': '.json'})).json()
        self.assertEqual(mail.outbox[0].to, [esquema['info']['contact']['email']])

    def test_rechaza_un_destino_invalido_sin_enviar(self):
        with self.assertRaisesMessage(CommandError, 'Correo de destino inválido'):
            call_command('probar_contacto_api', para='no-es-un-correo', stdout=StringIO())
        self.assertEqual(mail.outbox, [])

    @override_settings(MAILERS={'default': {'BACKEND': 'django.core.mail.backends.console.EmailBackend'}})
    def test_sin_smtp_avisa_que_el_correo_solo_se_mostro_en_consola(self):
        salida = StringIO()
        call_command('probar_contacto_api', stdout=salida)
        self.assertIn('no se envió', salida.getvalue())
