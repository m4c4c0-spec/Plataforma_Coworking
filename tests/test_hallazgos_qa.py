"""Reglas agregadas tras la revisión de QA: período de la reserva, teléfono, textos y contraseñas."""

from datetime import timedelta

from django.core import mail
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from cowork.models import Cuenta, Reserva

from .test_gestion import DatosCoworkTests


class PeriodoReservaTests(DatosCoworkTests):
    def enviar(self, **cambios):
        self.client.force_login(self.admin.cuenta)
        return self.client.post(reverse('crear_reserva'), self.datos_formulario_reserva(**cambios))

    @staticmethod
    def texto(fecha):
        return timezone.localtime(fecha).strftime('%Y-%m-%dT%H:%M')

    def test_formulario_rechaza_una_reserva_que_empieza_en_el_pasado(self):
        ayer = timezone.now() - timedelta(days=1)
        respuesta = self.enviar(inicio=self.texto(ayer), fin=self.texto(ayer + timedelta(hours=1)))
        self.assertContains(respuesta, 'no puede comenzar en una fecha u hora pasada')
        self.assertFalse(Reserva.objects.exists())

    def test_formulario_rechaza_una_reserva_mas_larga_que_el_maximo(self):
        fin = self.inicio + Reserva.DURACION_MAXIMA + timedelta(minutes=1)
        respuesta = self.enviar(fin=self.texto(fin))
        self.assertContains(respuesta, 'como máximo 12 horas')
        self.assertFalse(Reserva.objects.exists())

    def test_formulario_acepta_la_duracion_maxima_exacta(self):
        inicio = self.inicio.replace(second=0, microsecond=0)
        respuesta = self.enviar(inicio=self.texto(inicio), fin=self.texto(inicio + Reserva.DURACION_MAXIMA))
        self.assertRedirects(respuesta, reverse('listado_reservas'))
        self.assertEqual(Reserva.objects.count(), 1)

    def test_api_aplica_las_mismas_reglas(self):
        api = APIClient(HTTP_HOST='localhost')
        api.force_login(self.miembro.cuenta)
        ayer = timezone.now() - timedelta(days=1)
        datos = {'espacio': self.espacio.pk, 'cantidad_personas': 1}
        respuesta = api.post(reverse('api:reserva-list'), {
            **datos, 'inicio': ayer.isoformat(), 'fin': (ayer + timedelta(hours=1)).isoformat(),
        }, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('inicio', respuesta.json())
        respuesta = api.post(reverse('api:reserva-list'), {
            **datos, 'inicio': self.inicio.isoformat(), 'fin': (self.inicio + timedelta(days=2)).isoformat(),
        }, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('fin', respuesta.json())
        self.assertFalse(Reserva.objects.exists())

    def test_una_reserva_antigua_se_puede_seguir_confirmando_y_finalizando(self):
        pasado = timezone.now() - timedelta(days=5)
        reserva = self.nueva_reserva(inicio=pasado, fin=pasado + timedelta(hours=2))
        reserva.confirmar(self.admin)
        reserva.finalizar(self.admin)
        self.assertEqual(reserva.estado, Reserva.Estado.FINALIZADA)

    def test_formulario_de_reserva_en_espanol_y_con_minimo_de_una_persona(self):
        self.client.force_login(self.admin.cuenta)
        respuesta = self.client.get(reverse('crear_reserva'))
        self.assertContains(respuesta, 'Selecciona una opción')
        self.assertNotContains(respuesta, 'Select an option')
        self.assertContains(respuesta, 'min="1"')


class RegistroTelefonoTests(DatosCoworkTests):
    def registrar(self, telefono):
        return self.client.post(reverse('registro'), {
            'username': 'tel_prueba', 'first_name': 'Tel', 'last_name': '', 'email': 'tel@example.com',
            'telefono': telefono, 'password1': 'ClaveSegura-739!', 'password2': 'ClaveSegura-739!',
        })

    def test_rechaza_un_telefono_que_no_son_digitos(self):
        for telefono in ('<b>abc</b>', 'abc', '12', '+1234567890123456'):
            with self.subTest(telefono=telefono):
                self.assertContains(self.registrar(telefono), 'Ingresa un teléfono válido')
                self.assertFalse(Cuenta.objects.filter(username='tel_prueba').exists())

    def test_acepta_telefono_vacio(self):
        self.assertRedirects(self.registrar(''), reverse('reservas'))
        self.assertIsNone(Cuenta.objects.get(username='tel_prueba').telefono)


class PantallasDeContrasenaTests(DatosCoworkTests):
    def test_usan_las_plantillas_de_la_aplicacion_y_no_las_del_admin(self):
        self.client.force_login(self.miembro.cuenta)
        rutas = [
            reverse('password_change'), reverse('password_change_done'), reverse('password_reset'),
            reverse('password_reset_done'), reverse('password_reset_complete'),
            reverse('password_reset_confirm', args=['x', 'y-z']),
        ]
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                respuesta = self.client.get(ruta)
                self.assertEqual(respuesta.status_code, 200)
                self.assertTemplateUsed(respuesta, 'cowork/base.html')
                self.assertNotContains(respuesta, 'Administración de Django')
                self.assertContains(respuesta, 'Plataforma Coworking')

    def test_recuperar_y_cambiar_la_contrasena_de_punta_a_punta(self):
        cuenta = self.miembro.cuenta
        cuenta.email = self.miembro.correo
        cuenta.save(update_fields=['email'])
        self.assertRedirects(
            self.client.post(reverse('password_reset'), {'email': self.miembro.correo}),
            reverse('password_reset_done'),
        )
        self.assertEqual(len(mail.outbox), 1)
        enlace = next(p for p in mail.outbox[0].body.split() if '/reset/' in p)
        ruta = '/' + enlace.split('/', 3)[3]
        formulario = self.client.get(ruta, follow=True)
        self.assertContains(formulario, 'Nueva contraseña')
        respuesta = self.client.post(
            formulario.redirect_chain[-1][0],
            {'new_password1': 'OtraClave-Segura-481!', 'new_password2': 'OtraClave-Segura-481!'},
        )
        self.assertRedirects(respuesta, reverse('password_reset_complete'))
        self.assertTrue(self.client.login(username=cuenta.username, password='OtraClave-Segura-481!'))
