"""Vista pública, navegación entre pantallas, URLs visibles y registros del servidor."""

from django.conf import settings
from django.urls import reverse

from cowork.models import Sede

from .test_gestion import DatosCoworkTests


class NavegacionYRutasVisiblesTests(DatosCoworkTests):
    def test_la_bienvenida_es_publica_y_enlaza_a_ingresar_y_registrarse(self):
        respuesta = self.client.get(reverse('bienvenida'))
        self.assertEqual(respuesta.status_code, 200)
        for nombre in ('inicio', 'login', 'registro'):
            self.assertContains(respuesta, reverse(nombre))

    def test_el_menu_enlaza_todas_las_pantallas(self):
        self.client.force_login(self.admin.cuenta)
        respuesta = self.client.get(reverse('listado_sedes'))
        for nombre in (
            'inicio', 'espacios', 'reservas', 'sedes', 'tipos_espacio', 'usuarios', 'reportes',
            'listado_espacios', 'listado_reservas', 'listado_sedes', 'listado_tipos_espacio',
            'listado_usuarios', 'crear_sede', 'logout',
        ):
            with self.subTest(enlace=nombre):
                self.assertContains(respuesta, f'href="{reverse(nombre)}"' if nombre != 'logout' else reverse(nombre))
        fila = reverse('detalle_sede', args=[self.sede.pk])
        self.assertContains(respuesta, fila)
        self.assertContains(self.client.get(fila), reverse('listado_sedes'))

    def test_cada_pantalla_muestra_su_url(self):
        self.client.force_login(self.admin.cuenta)
        rutas = [
            reverse('listado_sedes'), reverse('crear_sede'), reverse('detalle_sede', args=[self.sede.pk]),
            reverse('actualizar_sede', args=[self.sede.pk]), reverse('eliminar_sede', args=[self.sede.pk]),
            reverse('listado_usuarios'), reverse('listado_reservas'), reverse('reservas'),
        ]
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                self.assertContains(self.client.get(ruta), f'<code>{ruta}</code>')


class RegistrosDelServidorTests(DatosCoworkTests):
    def test_configuracion_de_registros(self):
        self.assertIn('cowork', settings.LOGGING['loggers'])
        self.assertEqual(settings.LOGGING['loggers']['cowork']['handlers'], ['consola'])

    def test_el_crud_deja_registro_de_cada_operacion(self):
        self.client.force_login(self.admin.cuenta)
        datos = {'nombre': 'Sur', 'direccion': 'Av. 2', 'ciudad': 'Temuco', 'activa': 'on'}
        with self.assertLogs('cowork', level='INFO') as registros:
            self.client.post(reverse('crear_sede'), datos)
            sede = Sede.objects.get(nombre='Sur')
            self.client.post(reverse('cambiar_estado_sede', args=[sede.pk]), {'activa': 'false'})
            self.client.post(reverse('eliminar_sede', args=[self.sede.pk]))
            self.client.post(reverse('eliminar_sede', args=[sede.pk]))
        salida = '\n'.join(registros.output)
        self.assertIn(f'"admin" guardó sede #{sede.pk} (POST {reverse("crear_sede")})', salida)
        self.assertIn(f'"admin" guardó sede #{sede.pk} (POST /sedes/{sede.pk}/cambiar_estado_sede/)', salida)
        self.assertIn(f'se rechazó eliminar sede #{self.sede.pk}', salida)
        self.assertIn(f'"admin" eliminó sede #{sede.pk}', salida)

    def test_la_autenticacion_y_el_registro_dejan_registro(self):
        with self.assertLogs('cowork', level='INFO') as registros:
            self.client.post('/login/', {'username': 'miembro', 'password': 'incorrecta'})
            self.client.post('/login/', {'username': 'miembro', 'password': 'ClaveSegura-739!'})
            self.client.post('/logout/')
            self.client.post(reverse('registro'), {
                'username': 'nueva_cuenta', 'first_name': 'Eva', 'last_name': '', 'email': 'eva@example.com',
                'telefono': '', 'password1': 'ClaveSegura-739!', 'password2': 'ClaveSegura-739!',
            })
        salida = '\n'.join(registros.output)
        self.assertIn('intento fallido de ingreso con el usuario "miembro"', salida)
        self.assertIn('"miembro" inició sesión', salida)
        self.assertIn('"miembro" cerró sesión', salida)
        self.assertIn('se creó la cuenta "nueva_cuenta"', salida)
        self.assertNotIn('ClaveSegura', salida)
