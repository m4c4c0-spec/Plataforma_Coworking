"""Uso de request.session: datos propios guardados al iniciar sesión y leídos en /inicio/."""

from django.conf import settings
from django.contrib.sessions.models import Session
from django.urls import reverse

from .test_gestion import DatosCoworkTests

CREDENCIALES = {'username': 'miembro', 'password': 'ClaveSegura-739!'}


class SesionTests(DatosCoworkTests):
    def test_el_login_guarda_datos_en_la_sesion(self):
        self.client.post(reverse('login'), CREDENCIALES)
        sesion = self.client.session
        self.assertEqual(sesion['mensaje_bienvenida'], '¡Bienvenido, miembro!')
        self.assertIn('inicio_sesion', sesion)
        self.assertEqual(sesion['visitas_inicio'], 0)

    def test_inicio_lee_y_borra_el_mensaje_y_cuenta_visitas(self):
        self.client.post(reverse('login'), CREDENCIALES)
        primera = self.client.get(reverse('inicio'))
        self.assertContains(primera, '¡Bienvenido, miembro!')
        self.assertContains(primera, 'Visitas a esta página en la sesión: <strong>1</strong>')
        self.assertNotIn('mensaje_bienvenida', self.client.session)

        segunda = self.client.get(reverse('inicio'))
        self.assertNotContains(segunda, '¡Bienvenido, miembro!')
        self.assertContains(segunda, 'Visitas a esta página en la sesión: <strong>2</strong>')
        self.assertEqual(self.client.session['visitas_inicio'], 2)
        self.assertContains(segunda, f'tras {settings.SESSION_COOKIE_AGE // 60} minutos sin actividad')
        self.assertContains(segunda, 'o al cerrar el navegador')

    def test_la_sesion_se_guarda_en_la_base_de_datos(self):
        self.client.post(reverse('login'), CREDENCIALES)
        self.client.get(reverse('inicio'))
        datos = Session.objects.get(session_key=self.client.session.session_key).get_decoded()
        self.assertEqual(datos['visitas_inicio'], 1)
        self.assertEqual(datos['_auth_user_id'], str(self.miembro.cuenta_id))

    def test_el_logout_elimina_la_sesion(self):
        self.client.post(reverse('login'), CREDENCIALES)
        clave = self.client.session.session_key
        self.client.post(reverse('logout'))
        self.assertFalse(Session.objects.filter(session_key=clave).exists())
        self.assertNotIn('visitas_inicio', self.client.session)

    def test_sin_sesion_el_inicio_no_muestra_datos_de_sesion(self):
        respuesta = self.client.get(reverse('inicio'))
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotContains(respuesta, 'Visitas a esta página')
