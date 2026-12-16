"""Grupos y permisos de Django: PermissionRequiredMixin, CRUD de grupos, perms en plantillas y 403."""

from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group, Permission
from django.urls import reverse

from cowork import views
from cowork.grupos import GRUPO_ADMINISTRADORES, GRUPO_MIEMBROS, PERMISOS_MIEMBROS
from cowork.models import Usuario

from .test_gestion import DatosCoworkTests


def permiso(nombre):
    app, codename = nombre.split('.')
    return Permission.objects.get(content_type__app_label=app, codename=codename)


class GruposDelSistemaTests(DatosCoworkTests):
    def test_existen_los_grupos_con_sus_permisos(self):
        miembros = Group.objects.get(name=GRUPO_MIEMBROS)
        self.assertEqual(
            {f'{p.content_type.app_label}.{p.codename}' for p in miembros.permissions.all()}, set(PERMISOS_MIEMBROS),
        )
        administradores = Group.objects.get(name=GRUPO_ADMINISTRADORES).permissions
        for nombre in ('cowork.add_sede', 'cowork.delete_usuario', 'cowork.confirmar_reserva',
                       'cowork.ver_reportes', 'auth.change_group'):
            with self.subTest(permiso=nombre):
                self.assertTrue(administradores.filter(pk=permiso(nombre).pk).exists())

    def test_cada_perfil_queda_en_el_grupo_de_su_rol(self):
        self.assertEqual(list(self.admin.cuenta.groups.values_list('name', flat=True)), [GRUPO_ADMINISTRADORES])
        self.assertEqual(list(self.miembro.cuenta.groups.values_list('name', flat=True)), [GRUPO_MIEMBROS])
        self.assertTrue(self.admin.cuenta.has_perm('cowork.add_sede'))
        self.assertFalse(self.miembro.cuenta.has_perm('cowork.add_sede'))
        self.assertTrue(self.miembro.cuenta.has_perm('cowork.add_reserva'))

    def test_cambiar_el_rol_cambia_el_grupo(self):
        self.miembro.rol = Usuario.Rol.ADMINISTRADOR
        self.miembro.guardar(self.admin)
        self.assertEqual(list(self.miembro.cuenta.groups.values_list('name', flat=True)), [GRUPO_ADMINISTRADORES])

    def test_registro_publico_deja_la_cuenta_en_miembros(self):
        respuesta = self.client.post(reverse('registro'), {
            'username': 'nueva', 'first_name': 'Nora', 'last_name': 'Rey', 'email': 'nueva@example.com',
            'telefono': '+56911111111', 'password1': 'ClaveSegura-739!', 'password2': 'ClaveSegura-739!',
        })
        self.assertEqual(respuesta.status_code, 302)
        cuenta = get_user_model().objects.get(username='nueva')
        self.assertEqual(list(cuenta.groups.values_list('name', flat=True)), [GRUPO_MIEMBROS])

    def test_quitar_un_permiso_al_grupo_quita_el_acceso(self):
        Group.objects.get(name=GRUPO_MIEMBROS).permissions.remove(permiso('cowork.view_reserva'))
        self.client.force_login(self.miembro.cuenta)
        self.assertEqual(self.client.get(reverse('listado_reservas')).status_code, 403)
        # La regla del negocio también lo exige (por ejemplo, la API y las pantallas).
        self.assertFalse(Usuario.objects.get(pk=self.miembro.pk).puedeRealizar('ver_reservas'))


class VistasConPermisosTests(DatosCoworkTests):
    def test_las_vistas_del_crud_usan_login_y_permission_required(self):
        esperados = {
            'SedeListView': 'cowork.view_sede', 'SedeCreateView': 'cowork.add_sede',
            'SedeUpdateView': 'cowork.change_sede', 'SedeDeleteView': 'cowork.delete_sede',
            'EspacioListView': 'cowork.view_espacio', 'ReservaCreateView': 'cowork.add_reserva',
            'UsuarioDeleteView': 'cowork.delete_usuario', 'ListadoGrupos': 'auth.view_group',
            'CrearGrupo': 'auth.add_group', 'ActualizarGrupo': 'auth.change_group', 'EliminarGrupo': 'auth.delete_group',
        }
        for nombre, permiso_requerido in esperados.items():
            vista = getattr(views, nombre)
            with self.subTest(vista=nombre):
                self.assertTrue(issubclass(vista, LoginRequiredMixin))
                self.assertTrue(issubclass(vista, PermissionRequiredMixin))
                self.assertEqual(vista.permission_required, permiso_requerido)
                # LoginRequiredMixin va antes que PermissionRequiredMixin.
                mro = vista.__mro__
                self.assertLess(mro.index(LoginRequiredMixin), mro.index(PermissionRequiredMixin))

    def test_sin_sesion_redirige_al_login(self):
        respuesta = self.client.get(reverse('listado_grupos'))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse('login'), respuesta['Location'])

    def test_miembro_sin_permiso_recibe_la_pagina_403(self):
        self.client.force_login(self.miembro.cuenta)
        for ruta in (reverse('listado_sedes'), reverse('crear_espacio'), reverse('listado_grupos'),
                     reverse('listado_usuarios')):
            with self.subTest(ruta=ruta):
                respuesta = self.client.get(ruta)
                self.assertEqual(respuesta.status_code, 403)
                self.assertTemplateUsed(respuesta, 'cowork/403.html')
                self.assertContains(respuesta, 'No tienes permiso', status_code=403)

    def test_miembro_si_accede_a_lo_que_su_grupo_permite(self):
        self.client.force_login(self.miembro.cuenta)
        for ruta in (reverse('listado_espacios'), reverse('listado_reservas'), reverse('crear_reserva')):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(ruta).status_code, 200)

    def test_permiso_directo_se_reconoce_pero_la_regla_del_rol_sigue_aplicando(self):
        # Django reconoce también los permisos asignados directamente al usuario.
        self.miembro.cuenta.user_permissions.add(permiso('auth.view_group'))
        self.client.force_login(self.miembro.cuenta)
        self.assertEqual(self.client.get(reverse('listado_grupos')).status_code, 403)  # el perfil no es admin
        self.assertTrue(get_user_model().objects.get(pk=self.miembro.cuenta.pk).has_perm('auth.view_group'))

    def test_las_plantillas_muestran_acciones_segun_perms(self):
        self.client.force_login(self.miembro.cuenta)
        html = self.client.get(reverse('listado_espacios')).content.decode()
        self.assertNotIn(reverse('crear_espacio'), html)
        self.assertNotIn(reverse('listado_grupos'), html)
        self.assertNotIn(reverse('eliminar_espacio', args=[self.espacio.pk]), html)
        self.client.force_login(self.admin.cuenta)
        html = self.client.get(reverse('listado_espacios')).content.decode()
        self.assertIn(reverse('crear_espacio'), html)
        self.assertIn(reverse('listado_grupos'), html)
        self.assertIn(reverse('eliminar_espacio', args=[self.espacio.pk]), html)


class CrudGruposTests(DatosCoworkTests):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.admin.cuenta)

    def test_listado_y_detalle(self):
        respuesta = self.client.get(reverse('listado_grupos'))
        self.assertContains(respuesta, GRUPO_ADMINISTRADORES)
        self.assertContains(respuesta, GRUPO_MIEMBROS)
        grupo = Group.objects.get(name=GRUPO_MIEMBROS)
        respuesta = self.client.get(reverse('detalle_grupo', args=[grupo.pk]))
        self.assertContains(respuesta, 'cowork.add_reserva')
        self.assertContains(respuesta, self.miembro.cuenta.username)

    def test_crear_grupo_con_permisos_y_usuarios(self):
        respuesta = self.client.post(reverse('crear_grupo'), {
            'name': 'Recepción',
            'permissions': [permiso('cowork.view_sede').pk, permiso('cowork.view_usuario').pk],
            'usuarios': [self.otro.cuenta.pk],
        })
        self.assertRedirects(respuesta, reverse('listado_grupos'))
        grupo = Group.objects.get(name='Recepción')
        self.assertEqual(grupo.permissions.count(), 2)
        self.assertEqual(list(grupo.user_set.all()), [self.otro.cuenta])
        self.assertTrue(get_user_model().objects.get(pk=self.otro.cuenta.pk).has_perm('cowork.view_sede'))

    def test_editar_grupo_reemplaza_permisos_y_usuarios(self):
        grupo = Group.objects.create(name='Temporal')
        grupo.user_set.add(self.otro.cuenta)
        respuesta = self.client.post(reverse('actualizar_grupo', args=[grupo.pk]), {
            'name': 'Temporal 2', 'permissions': [permiso('cowork.view_espacio').pk], 'usuarios': [self.miembro.cuenta.pk],
        })
        self.assertRedirects(respuesta, reverse('listado_grupos'))
        grupo.refresh_from_db()
        self.assertEqual(grupo.name, 'Temporal 2')
        self.assertEqual(list(grupo.user_set.all()), [self.miembro.cuenta])

    def test_agregar_a_administradores_cambia_el_rol(self):
        grupo = Group.objects.get(name=GRUPO_ADMINISTRADORES)
        respuesta = self.client.post(reverse('actualizar_grupo', args=[grupo.pk]), {
            'name': GRUPO_ADMINISTRADORES,
            'permissions': list(grupo.permissions.values_list('pk', flat=True)),
            'usuarios': [self.admin.cuenta.pk, self.miembro.cuenta.pk],
        })
        self.assertRedirects(respuesta, reverse('listado_grupos'))
        self.miembro.refresh_from_db()
        self.assertEqual(self.miembro.rol, Usuario.Rol.ADMINISTRADOR)
        self.assertNotIn(GRUPO_MIEMBROS, self.miembro.cuenta.groups.values_list('name', flat=True))

    def test_no_puede_quitarse_a_si_mismo_de_administradores(self):
        grupo = Group.objects.get(name=GRUPO_ADMINISTRADORES)
        respuesta = self.client.post(reverse('actualizar_grupo', args=[grupo.pk]), {
            'name': GRUPO_ADMINISTRADORES, 'permissions': [], 'usuarios': [],
        })
        self.assertContains(respuesta, 'No puedes quitarte del grupo Administradores.')
        self.assertTrue(grupo.user_set.filter(pk=self.admin.cuenta.pk).exists())

    def test_los_grupos_del_sistema_no_se_renombran_ni_eliminan(self):
        grupo = Group.objects.get(name=GRUPO_MIEMBROS)
        self.client.post(reverse('actualizar_grupo', args=[grupo.pk]), {
            'name': 'Otro nombre', 'permissions': list(grupo.permissions.values_list('pk', flat=True)), 'usuarios': [],
        })
        self.assertTrue(Group.objects.filter(name=GRUPO_MIEMBROS).exists())
        respuesta = self.client.post(reverse('eliminar_grupo', args=[grupo.pk]))
        self.assertRedirects(respuesta, reverse('listado_grupos'))
        self.assertTrue(Group.objects.filter(pk=grupo.pk).exists())

    def test_eliminar_un_grupo_propio(self):
        grupo = Group.objects.create(name='Para borrar')
        self.assertContains(self.client.get(reverse('eliminar_grupo', args=[grupo.pk])), 'Para borrar')
        respuesta = self.client.post(reverse('eliminar_grupo', args=[grupo.pk]))
        self.assertRedirects(respuesta, reverse('listado_grupos'))
        self.assertFalse(Group.objects.filter(pk=grupo.pk).exists())
