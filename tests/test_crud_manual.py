"""CRUD manual con vistas genéricas, modelo de usuario propio e inicio de sesión de Django."""

from django.conf import settings
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import AbstractUser
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from cowork import views
from cowork.models import Cuenta, Espacio, EventoAuditoria, Reserva, Sede, TipoEspacio, Usuario

from .test_gestion import DatosCoworkTests


class VistasGenericasTests(DatosCoworkTests):
    def test_cada_entidad_usa_las_vistas_genericas_y_exige_sesion(self):
        esperadas = {
            'ListView': ListView, 'CreateView': CreateView, 'UpdateView': UpdateView,
            'DetailView': DetailView, 'DeleteView': DeleteView,
        }
        for entidad in ('Sede', 'TipoEspacio', 'Espacio', 'Reserva', 'Usuario'):
            for sufijo, generica in esperadas.items():
                vista = getattr(views, f'{entidad}{sufijo}')
                with self.subTest(vista=vista.__name__):
                    self.assertTrue(issubclass(vista, generica))
                    self.assertTrue(issubclass(vista, LoginRequiredMixin))
        for entidad in ('Sede', 'Espacio', 'Usuario'):
            self.assertTrue(issubclass(getattr(views, f'{entidad}CambiarEstadoView'), UpdateView))

    def test_sin_sesion_redirige_al_inicio_de_sesion(self):
        rutas = [
            reverse('listado_sedes'), reverse('listado_tipos_espacio'), reverse('listado_espacios'),
            reverse('listado_reservas'), reverse('listado_usuarios'), reverse('crear_sede'),
            reverse('lista_usuarios'), reverse('lista_reservas'),
            reverse('detalle_sede', args=[self.sede.pk]), reverse('eliminar_espacio', args=[self.espacio.pk]),
        ]
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                self.assertRedirects(self.client.get(ruta), f'{reverse("login")}?next={ruta}')
        respuesta = self.client.post(reverse('cambiar_estado_sede', args=[self.sede.pk]), {'activa': 'false'})
        self.assertEqual(respuesta.status_code, 302)
        self.sede.refresh_from_db()
        self.assertTrue(self.sede.activa)

    def test_miembro_no_accede_a_la_gestion_de_catalogos_ni_usuarios(self):
        self.client.force_login(self.miembro.cuenta)
        for nombre in ('listado_sedes', 'listado_tipos_espacio', 'listado_usuarios', 'crear_sede', 'crear_espacio', 'crear_usuario'):
            with self.subTest(ruta=nombre):
                self.assertEqual(self.client.get(reverse(nombre)).status_code, 403)
        respuesta = self.client.post(reverse('eliminar_espacio', args=[self.espacio.pk]))
        self.assertEqual(respuesta.status_code, 403)
        self.assertTrue(Espacio.objects.filter(pk=self.espacio.pk).exists())

    def test_listados_usan_su_plantilla_y_object_list(self):
        self.client.force_login(self.admin.cuenta)
        plantillas = {
            'listado_sedes': 'cowork/lista_sedes.html',
            'listado_tipos_espacio': 'cowork/lista_tipos_espacio.html',
            'listado_espacios': 'cowork/lista_espacios.html',
            'listado_reservas': 'cowork/lista_reservas.html',
            'listado_usuarios': 'cowork/lista_usuarios.html',
        }
        for nombre, plantilla in plantillas.items():
            with self.subTest(ruta=nombre):
                respuesta = self.client.get(reverse(nombre))
                self.assertEqual(respuesta.status_code, 200)
                self.assertTemplateUsed(respuesta, plantilla)
                self.assertIn('object_list', respuesta.context)
        self.assertContains(self.client.get(reverse('listado_sedes')), reverse('crear_sede'))


class SedeCRUDTests(DatosCoworkTests):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.admin.cuenta)

    def test_crear_editar_y_ver_detalle_registran_auditoria(self):
        datos = {'nombre': 'Norte', 'direccion': 'Av. 1', 'ciudad': 'Antofagasta', 'activa': 'on'}
        self.assertContains(self.client.get(reverse('crear_sede')), 'Crear sede')
        self.assertRedirects(self.client.post(reverse('crear_sede'), datos), reverse('listado_sedes'))
        sede = Sede.objects.get(nombre='Norte')
        self.assertTrue(EventoAuditoria.objects.filter(
            actor=self.admin, accion='crear', tipo_entidad='sede', id_entidad=sede.pk,
        ).exists())

        respuesta = self.client.get(reverse('actualizar_sede', args=[sede.pk]))
        self.assertContains(respuesta, 'Antofagasta')
        datos['ciudad'] = 'Calama'
        self.assertRedirects(self.client.post(reverse('actualizar_sede', args=[sede.pk]), datos), reverse('listado_sedes'))
        sede.refresh_from_db()
        self.assertEqual(sede.ciudad, 'Calama')
        self.assertTrue(EventoAuditoria.objects.filter(accion='actualizar', tipo_entidad='sede', id_entidad=sede.pk).exists())

        respuesta = self.client.get(reverse('detalle_sede', args=[sede.pk]))
        self.assertTemplateUsed(respuesta, 'cowork/detalle_sede.html')
        self.assertContains(respuesta, 'Calama')
        self.assertEqual(self.client.get(reverse('detalle_sede', args=[999999])).status_code, 404)

    def test_formulario_invalido_vuelve_a_mostrar_los_errores(self):
        respuesta = self.client.post(reverse('crear_sede'), {'nombre': '', 'direccion': 'x', 'ciudad': 'y'})
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.context['form'].errors['nombre'])
        self.assertFalse(Sede.objects.filter(direccion='x').exists())

    def test_cambiar_estado_deshabilita_y_habilita_sin_eliminar(self):
        ruta = reverse('cambiar_estado_sede', args=[self.sede.pk])
        self.assertEqual(self.client.get(ruta).status_code, 405)
        self.assertRedirects(self.client.post(ruta, {'activa': 'false'}), reverse('listado_sedes'))
        self.sede.refresh_from_db()
        self.assertFalse(self.sede.activa)
        self.assertContains(self.client.get(reverse('listado_sedes')), 'Deshabilitada')
        self.client.post(ruta, {'activa': 'true'})
        self.sede.refresh_from_db()
        self.assertTrue(self.sede.activa)
        self.assertEqual(EventoAuditoria.objects.filter(accion='actualizar', tipo_entidad='sede').count(), 2)

    def test_eliminar_respeta_las_reglas_del_modelo(self):
        ruta = reverse('eliminar_sede', args=[self.sede.pk])
        respuesta = self.client.get(ruta)
        self.assertTemplateUsed(respuesta, 'cowork/eliminar_crud.html')
        respuesta = self.client.post(ruta, follow=True)
        self.assertContains(respuesta, 'No se puede eliminar una sede con espacios')
        self.assertTrue(Sede.objects.filter(pk=self.sede.pk).exists())

        vacia = Sede.objects.create(nombre='Vacía', direccion='Calle 2', ciudad='Santiago')
        self.assertRedirects(self.client.post(reverse('eliminar_sede', args=[vacia.pk])), reverse('listado_sedes'))
        self.assertFalse(Sede.objects.filter(pk=vacia.pk).exists())
        self.assertTrue(EventoAuditoria.objects.filter(accion='eliminar', tipo_entidad='sede', id_entidad=vacia.pk).exists())


class CatalogoYEspacioCRUDTests(DatosCoworkTests):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.admin.cuenta)

    def test_crud_de_tipos_de_espacio(self):
        self.assertRedirects(
            self.client.post(reverse('crear_tipo_espacio'), {'nombre': 'Oficina', 'descripcion': 'Privada'}),
            reverse('listado_tipos_espacio'),
        )
        tipo = TipoEspacio.objects.get(nombre='Oficina')
        self.client.post(reverse('actualizar_tipo_espacio', args=[tipo.pk]), {'nombre': 'Oficina', 'descripcion': 'Cerrada'})
        tipo.refresh_from_db()
        self.assertEqual(tipo.descripcion, 'Cerrada')
        self.assertContains(self.client.get(reverse('detalle_tipo_espacio', args=[tipo.pk])), 'Cerrada')
        respuesta = self.client.post(reverse('crear_tipo_espacio'), {'nombre': 'Oficina', 'descripcion': ''})
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.context['form'].errors)
        self.client.post(reverse('eliminar_tipo_espacio', args=[tipo.pk]))
        self.assertFalse(TipoEspacio.objects.filter(pk=tipo.pk).exists())
        respuesta = self.client.post(reverse('eliminar_tipo_espacio', args=[self.tipo.pk]), follow=True)
        self.assertContains(respuesta, 'No se puede eliminar un tipo con espacios asociados')

    def test_crud_de_espacios_y_cambio_de_estado(self):
        datos = {
            'sede': self.sede.pk, 'tipo': self.tipo.pk, 'nombre': 'Sala 2', 'capacidad': 6,
            'estado': 'disponible', 'descripcion_publica': 'Con pizarra', 'observaciones_privadas': '',
        }
        self.assertRedirects(self.client.post(reverse('crear_espacio'), datos), reverse('listado_espacios'))
        espacio = Espacio.objects.get(nombre='Sala 2')
        datos['capacidad'] = 8
        self.client.post(reverse('actualizar_espacio', args=[espacio.pk]), datos)
        espacio.refresh_from_db()
        self.assertEqual(espacio.capacidad, 8)
        respuesta = self.client.get(reverse('detalle_espacio', args=[espacio.pk]))
        self.assertTemplateUsed(respuesta, 'cowork/detalle_espacio.html')
        self.assertEqual(respuesta.context['espacio'], espacio)

        ruta = reverse('cambiar_estado_espacio', args=[espacio.pk])
        self.assertRedirects(self.client.post(ruta, {'estado': 'inactivo'}), reverse('listado_espacios'))
        espacio.refresh_from_db()
        self.assertEqual(espacio.estado, Espacio.Estado.INACTIVO)
        self.client.post(ruta, {'estado': 'no-existe'})
        espacio.refresh_from_db()
        self.assertEqual(espacio.estado, Espacio.Estado.INACTIVO)

        self.client.post(reverse('eliminar_espacio', args=[espacio.pk]))
        self.assertFalse(Espacio.objects.filter(pk=espacio.pk).exists())

    def test_crear_sala_solo_ofrece_tipos_sala_y_sedes_activas(self):
        oficina = TipoEspacio.objects.create(nombre='Oficina')
        cerrada = Sede.objects.create(nombre='Cerrada', direccion='Calle 3', ciudad='Santiago', activa=False)
        formulario = self.client.get(reverse('crear_sala')).context['form']
        self.assertNotIn(oficina, formulario.fields['tipo'].queryset)
        self.assertNotIn(cerrada, formulario.fields['sede'].queryset)
        datos = {'sede': self.sede.pk, 'tipo': self.tipo.pk, 'nombre': 'Sala nueva', 'capacidad': 5}
        self.assertRedirects(self.client.post(reverse('crear_sala'), datos), reverse('listado_espacios'))
        self.assertEqual(Espacio.objects.get(nombre='Sala nueva').estado, Espacio.Estado.DISPONIBLE)
        datos.update(tipo=oficina.pk, nombre='Otra')
        self.assertEqual(self.client.post(reverse('crear_sala'), datos).status_code, 200)
        self.assertFalse(Espacio.objects.filter(nombre='Otra').exists())

    def test_miembro_solo_ve_espacios_disponibles(self):
        inactivo = Espacio.objects.create(
            sede=self.sede, tipo=self.tipo, nombre='Bodega', capacidad=2, estado=Espacio.Estado.INACTIVO,
        )
        self.client.force_login(self.miembro.cuenta)
        respuesta = self.client.get(reverse('listado_espacios'))
        self.assertEqual(list(respuesta.context['object_list']), [self.espacio])
        self.assertNotContains(respuesta, 'Clave interna de mantenimiento')
        self.assertEqual(self.client.get(reverse('detalle_espacio', args=[inactivo.pk])).status_code, 404)
        respuesta = self.client.get(reverse('detalle_espacio', args=[self.espacio.pk]))
        self.assertNotContains(respuesta, 'Clave interna de mantenimiento')


class ReservaCRUDTests(DatosCoworkTests):
    def test_miembro_crea_edita_y_elimina_su_reserva(self):
        self.client.force_login(self.miembro.cuenta)
        respuesta = self.client.post(reverse('crear_reserva'), self.datos_formulario_reserva())
        self.assertRedirects(respuesta, reverse('listado_reservas'))
        reserva = Reserva.objects.get()
        self.assertEqual((reserva.usuario, reserva.estado), (self.miembro, Reserva.Estado.PENDIENTE))
        self.assertEqual(reserva.historial.count(), 1)

        datos = self.datos_formulario_reserva(cantidad_personas=3)
        self.assertRedirects(self.client.post(reverse('actualizar_reserva', args=[reserva.pk]), datos), reverse('listado_reservas'))
        reserva.refresh_from_db()
        self.assertEqual(reserva.cantidad_personas, 3)

        respuesta = self.client.get(reverse('detalle_reserva', args=[reserva.pk]))
        self.assertTemplateUsed(respuesta, 'cowork/detalle_reserva.html')
        self.assertContains(respuesta, 'Creación de la reserva')

        self.assertRedirects(self.client.post(reverse('eliminar_reserva', args=[reserva.pk])), reverse('listado_reservas'))
        self.assertFalse(Reserva.objects.exists())

    def test_reglas_de_la_reserva_se_muestran_en_el_formulario(self):
        self.client.force_login(self.miembro.cuenta)
        respuesta = self.client.post(reverse('crear_reserva'), self.datos_formulario_reserva(cantidad_personas=99))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.context['form'].errors)
        self.assertFalse(Reserva.objects.exists())

    def test_no_se_ven_ni_se_tocan_reservas_ajenas(self):
        ajena = self.nueva_reserva(usuario=self.otro)
        propia = self.nueva_reserva(inicio=self.inicio + self.fin.__sub__(self.inicio) * 2, fin=self.fin + (self.fin - self.inicio) * 2)
        self.client.force_login(self.miembro.cuenta)
        self.assertEqual(list(self.client.get(reverse('listado_reservas')).context['object_list']), [propia])
        for nombre in ('detalle_reserva', 'actualizar_reserva', 'eliminar_reserva'):
            with self.subTest(ruta=nombre):
                self.assertEqual(self.client.get(reverse(nombre, args=[ajena.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('eliminar_reserva', args=[ajena.pk])).status_code, 404)
        self.assertTrue(Reserva.objects.filter(pk=ajena.pk).exists())

        self.client.force_login(self.admin.cuenta)
        self.assertEqual(self.client.get(reverse('listado_reservas')).context['object_list'].count(), 2)

    def test_solo_se_editan_pendientes_y_no_se_eliminan_confirmadas(self):
        reserva = self.nueva_reserva()
        reserva.confirmar(self.admin)
        self.client.force_login(self.admin.cuenta)
        self.assertEqual(self.client.get(reverse('actualizar_reserva', args=[reserva.pk])).status_code, 403)
        respuesta = self.client.post(reverse('eliminar_reserva', args=[reserva.pk]), follow=True)
        self.assertContains(respuesta, 'Solo se pueden eliminar reservas pendientes o canceladas')
        self.assertTrue(Reserva.objects.filter(pk=reserva.pk).exists())


class UsuarioCRUDTests(DatosCoworkTests):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.admin.cuenta)

    def test_crear_usuario_crea_tambien_su_cuenta_de_acceso(self):
        datos = {
            'nombre_usuario': 'nueva', 'password': 'ClaveSegura-739!', 'nombre': 'Nueva',
            'apellido': 'Persona', 'correo': 'nueva@example.com', 'rol': Usuario.Rol.MIEMBRO,
        }
        self.assertRedirects(self.client.post(reverse('crear_usuario'), datos), reverse('listado_usuarios'))
        usuario = Usuario.objects.get(correo='nueva@example.com')
        self.assertIsInstance(usuario.cuenta, Cuenta)
        self.assertTrue(usuario.cuenta.check_password('ClaveSegura-739!'))

        datos.update(apellido='Editada', password='')
        self.assertRedirects(self.client.post(reverse('actualizar_usuario', args=[usuario.pk]), datos), reverse('listado_usuarios'))
        usuario.refresh_from_db()
        self.assertEqual((usuario.apellido, usuario.cuenta.last_name), ('Editada', 'Editada'))
        self.assertTrue(usuario.cuenta.check_password('ClaveSegura-739!'))

        respuesta = self.client.get(reverse('detalle_usuario', args=[usuario.pk]))
        self.assertTemplateUsed(respuesta, 'cowork/detalle_usuario.html')
        self.assertContains(respuesta, 'nueva@example.com')

    def test_cambiar_estado_bloquea_el_acceso_y_no_permite_autodeshabilitarse(self):
        ruta = reverse('cambiar_estado_usuario', args=[self.miembro.pk])
        self.assertRedirects(self.client.post(ruta, {'activo': 'false'}), reverse('listado_usuarios'))
        self.miembro.refresh_from_db()
        self.assertFalse(self.miembro.activo)
        self.assertFalse(self.miembro.cuenta.is_active)
        self.client.post(ruta, {'activo': 'true'})
        self.miembro.refresh_from_db()
        self.assertTrue(self.miembro.activo and self.miembro.cuenta.is_active)

        propia = reverse('cambiar_estado_usuario', args=[self.admin.pk])
        respuesta = self.client.post(propia, {'activo': 'false'}, follow=True)
        self.assertContains(respuesta, 'No puedes desactivar tu propia cuenta')
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.activo)

    def test_eliminar_usuario_borra_perfil_y_cuenta_si_no_tiene_historial(self):
        cuenta_id = self.otro.cuenta_id
        self.assertRedirects(self.client.post(reverse('eliminar_usuario', args=[self.otro.pk])), reverse('listado_usuarios'))
        self.assertFalse(Usuario.objects.filter(pk=self.otro.pk).exists())
        self.assertFalse(Cuenta.objects.filter(pk=cuenta_id).exists())

        self.nueva_reserva()
        respuesta = self.client.post(reverse('eliminar_usuario', args=[self.miembro.pk]), follow=True)
        self.assertContains(respuesta, 'No se puede eliminar un usuario con reservas')
        self.assertTrue(Usuario.objects.filter(pk=self.miembro.pk).exists())


class AutenticacionDjangoTests(DatosCoworkTests):
    def test_modelo_de_usuario_propio_extiende_abstractuser(self):
        self.assertEqual(settings.AUTH_USER_MODEL, 'cowork.Cuenta')
        self.assertIs(get_user_model(), Cuenta)
        self.assertTrue(issubclass(Cuenta, AbstractUser))
        self.assertIsInstance(admin.site.get_model_admin(Cuenta), UserAdmin)
        cuenta = Cuenta.objects.create_user(username='con_telefono', telefono='+56 9 1234 5678')
        self.assertEqual(str(cuenta), 'con_telefono')
        self.assertEqual(Cuenta.objects.get(pk=cuenta.pk).telefono, '+56 9 1234 5678')

    def test_configuracion_de_la_sesion(self):
        self.assertEqual(settings.SESSION_COOKIE_AGE, 3600)
        self.assertTrue(settings.SESSION_EXPIRE_AT_BROWSER_CLOSE)
        self.assertEqual(settings.SESSION_ENGINE, 'django.contrib.sessions.backends.db')

    def test_rutas_de_autenticacion_de_django(self):
        for ruta in ('/login/', '/accounts/login/', reverse('login')):
            with self.subTest(ruta=ruta):
                respuesta = self.client.get(ruta)
                self.assertEqual(respuesta.status_code, 200)
                self.assertTemplateUsed(respuesta, 'registration/login.html')
        self.assertContains(respuesta, reverse('password_reset'))
        self.assertContains(respuesta, reverse('registro'))
        self.assertEqual(self.client.get('/accounts/password_reset/').status_code, 200)

        credenciales = {'username': 'miembro', 'password': 'ClaveSegura-739!'}
        self.assertRedirects(self.client.post('/login/', credenciales), reverse('reservas'))
        self.assertEqual(self.client.session['_auth_user_id'], str(self.miembro.cuenta_id))
        self.assertRedirects(self.client.post('/logout/'), reverse('bienvenida'))
        self.assertNotIn('_auth_user_id', self.client.session)
        respuesta = self.client.post('/login/', {'username': 'miembro', 'password': 'incorrecta'})
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.context['form'].errors)

    def test_registro_crea_cuenta_perfil_miembro_e_inicia_sesion(self):
        respuesta = self.client.get(reverse('registro'))
        self.assertTemplateUsed(respuesta, 'registration/registro.html')
        datos = {
            'username': 'registrada', 'first_name': 'Rita', 'last_name': 'Soto',
            'email': 'Rita@Example.com', 'telefono': '+56 2 2345 6789',
            'password1': 'ClaveSegura-739!', 'password2': 'ClaveSegura-739!',
        }
        self.assertRedirects(self.client.post(reverse('registro'), datos), reverse('reservas'))
        cuenta = Cuenta.objects.get(username='registrada')
        self.assertEqual(cuenta.telefono, '+56 2 2345 6789')
        self.assertEqual(self.client.session['_auth_user_id'], str(cuenta.pk))
        perfil = Usuario.objects.get(cuenta=cuenta)
        self.assertEqual((perfil.rol, perfil.correo, perfil.nombre), (Usuario.Rol.MIEMBRO, 'rita@example.com', 'Rita'))
        self.assertFalse(cuenta.is_staff or cuenta.is_superuser)

    def test_registro_rechaza_correo_repetido_y_claves_distintas(self):
        datos = {
            'username': 'repetida', 'first_name': 'Otra', 'last_name': '', 'email': 'MIEMBRO@example.com',
            'telefono': '', 'password1': 'ClaveSegura-739!', 'password2': 'ClaveSegura-739!',
        }
        respuesta = self.client.post(reverse('registro'), datos)
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('email', respuesta.context['form'].errors)
        datos.update(email='otra@example.com', password2='Distinta-739!')
        respuesta = self.client.post(reverse('registro'), datos)
        self.assertIn('password2', respuesta.context['form'].errors)
        self.assertFalse(Cuenta.objects.filter(username='repetida').exists())
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_portada_e_inicio_ofrecen_registrarse_solo_sin_sesion(self):
        for nombre in ('bienvenida', 'inicio'):
            with self.subTest(pagina=nombre):
                self.assertContains(self.client.get(reverse(nombre)), reverse('registro'))
        self.assertContains(self.client.get(reverse('bienvenida')), reverse('login'))
        self.client.force_login(self.miembro.cuenta)
        for nombre in ('bienvenida', 'inicio'):
            with self.subTest(pagina=nombre, sesion=True):
                self.assertNotContains(self.client.get(reverse(nombre)), reverse('registro'))

    def test_la_bienvenida_muestra_el_formulario_de_registro_y_registra(self):
        respuesta = self.client.get(reverse('bienvenida'))
        self.assertContains(respuesta, 'Un espacio para trabajar mejor.')
        self.assertContains(respuesta, 'Crea tu cuenta')
        self.assertContains(respuesta, f'action="{reverse("registro")}"')
        for campo in ('username', 'first_name', 'email', 'telefono', 'password1', 'password2'):
            self.assertContains(respuesta, f'name="{campo}"')
        datos = {
            'username': 'desde_portada', 'first_name': 'Paz', 'last_name': '', 'email': 'paz@example.com',
            'telefono': '', 'password1': 'ClaveSegura-739!', 'password2': 'ClaveSegura-739!',
        }
        self.assertRedirects(self.client.post(reverse('registro'), datos), reverse('reservas'))
        respuesta = self.client.get(reverse('bienvenida'))
        self.assertNotContains(respuesta, 'Crea tu cuenta')
        self.assertContains(respuesta, 'Vista previa de disponibilidad de espacios')


class ListadosVaciosTests(DatosCoworkTests):
    """DataTables no admite filas con colspan: un listado vacío debe dejar el tbody sin filas."""

    def test_listado_de_reservas_vacio_no_rompe_datatables(self):
        self.client.force_login(self.miembro.cuenta)
        respuesta = self.client.get(reverse('listado_reservas'))
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotContains(respuesta, 'colspan')
        self.assertInHTML('<tbody></tbody>', respuesta.content.decode())

    def test_listado_de_usuarios_no_usa_fila_con_colspan(self):
        self.client.force_login(self.admin.cuenta)
        respuesta = self.client.get(reverse('listado_usuarios'))
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotContains(respuesta, 'colspan')

    def test_los_scripts_definen_el_mensaje_de_tabla_vacia(self):
        for archivo in ('lista_reservas.js', 'lista_usuarios.js', 'listados.js'):
            with self.subTest(archivo=archivo):
                ruta = settings.BASE_DIR / 'cowork' / 'static' / 'cowork' / 'js' / archivo
                self.assertIn('emptyTable', ruta.read_text(encoding='utf-8'))
