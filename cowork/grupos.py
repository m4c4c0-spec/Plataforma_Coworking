"""Grupos y permisos de Django de la plataforma.

Cada perfil (Usuario) pertenece al grupo de su rol y hereda sus permisos:

- Administradores: todos los permisos de la app cowork (add, change, view y delete de cada
  modelo, más confirmar_reserva, finalizar_reserva y ver_reportes) y los de auth.Group.
- Miembros: ver espacios y ver, crear, editar y eliminar reservas (las propias: esa
  restricción la aplican las reglas del negocio).

El rol y el grupo se mantienen sincronizados en los dos sentidos:
- Al guardar un Usuario, su cuenta pasa al grupo de su rol (post_save).
- Al agregar o quitar cuentas del grupo Administradores (por ejemplo, desde el CRUD de
  grupos o /admin/), el rol del perfil se actualiza (m2m_changed).
"""

import logging

from django.contrib.auth.models import Group, Permission
from django.db import transaction

logger = logging.getLogger(__name__)

GRUPO_ADMINISTRADORES = 'Administradores'
GRUPO_MIEMBROS = 'Miembros'
GRUPOS_DEL_SISTEMA = (GRUPO_ADMINISTRADORES, GRUPO_MIEMBROS)

PERMISOS_MIEMBROS = (
    'cowork.view_espacio',
    'cowork.view_reserva', 'cowork.add_reserva', 'cowork.change_reserva', 'cowork.delete_reserva',
)

PERMISOS_ADMINISTRADORES_AUTH = (
    'auth.view_group', 'auth.add_group', 'auth.change_group', 'auth.delete_group',
)


def buscar_permisos(nombres):
    """Convierte 'app.codename' en objetos Permission."""
    permisos = []
    for nombre in nombres:
        app, codename = nombre.split('.', 1)
        permisos.append(Permission.objects.get(content_type__app_label=app, codename=codename))
    return permisos


def permisos_administradores():
    cowork = Permission.objects.filter(content_type__app_label='cowork')
    return list(cowork) + buscar_permisos(PERMISOS_ADMINISTRADORES_AUTH)


def grupo_del_rol(rol):
    from .models import Usuario

    nombre = GRUPO_ADMINISTRADORES if rol == Usuario.Rol.ADMINISTRADOR else GRUPO_MIEMBROS
    return asegurar_grupos()[nombre]


def asegurar_grupos():
    """Crea los grupos del sistema con sus permisos si no existen.

    Si el grupo ya existe no se tocan sus permisos: los cambios hechos desde el CRUD de
    grupos o desde /admin/ se conservan.
    """
    grupos = {}
    for nombre, permisos in (
        (GRUPO_ADMINISTRADORES, permisos_administradores),
        (GRUPO_MIEMBROS, lambda: buscar_permisos(PERMISOS_MIEMBROS)),
    ):
        grupo, creado = Group.objects.get_or_create(name=nombre)
        if creado:
            grupo.permissions.set(permisos())
            logger.info('Permisos: se creó el grupo "%s" con %s permisos.', nombre, grupo.permissions.count())
        grupos[nombre] = grupo
    return grupos


def asignar_grupo_por_rol(usuario):
    """Deja la cuenta del perfil en el grupo de su rol y la quita del otro grupo del sistema."""
    destino = grupo_del_rol(usuario.rol)
    cuenta = usuario.cuenta
    otros = Group.objects.filter(name__in=GRUPOS_DEL_SISTEMA).exclude(pk=destino.pk)
    with transaction.atomic():
        cuenta.groups.remove(*otros)
        cuenta.groups.add(destino)


def sincronizar_roles_con_grupo():
    """El rol Administrador corresponde a pertenecer al grupo Administradores."""
    from .models import Usuario

    a_miembro = Usuario.objects.filter(rol=Usuario.Rol.ADMINISTRADOR).exclude(
        cuenta__groups__name=GRUPO_ADMINISTRADORES,
    )
    a_admin = Usuario.objects.filter(rol=Usuario.Rol.MIEMBRO, cuenta__groups__name=GRUPO_ADMINISTRADORES)
    miembros = asegurar_grupos()[GRUPO_MIEMBROS]
    for usuarios, rol in ((a_miembro, Usuario.Rol.MIEMBRO), (a_admin, Usuario.Rol.ADMINISTRADOR)):
        cuentas = []
        for usuario in usuarios.select_related('cuenta'):
            logger.info('Permisos: "%s" pasa al rol %s por su grupo.', usuario.cuenta.get_username(), rol.label)
            cuentas.append(usuario.cuenta)
        usuarios.update(rol=rol)
        # Cada perfil queda solo en el grupo del sistema de su nuevo rol.
        if rol == Usuario.Rol.ADMINISTRADOR:
            miembros.user_set.remove(*cuentas)
        else:
            miembros.user_set.add(*cuentas)


# Señales (se conectan en CoworkConfig.ready)


def crear_grupos_tras_migrar(sender, apps=None, using='default', **kwargs):
    """post_migrate: crea los grupos y deja a cada perfil existente en el grupo de su rol.

    Usa los modelos históricos que entrega la señal (apps): al migrar hacia atrás el esquema
    puede no coincidir con los modelos actuales.
    """
    from django.apps import apps as aplicaciones
    from django.contrib.auth.management import create_permissions
    from django.core.exceptions import FieldDoesNotExist

    # cowork va antes que auth en INSTALLED_APPS: esta señal puede correr antes de que Django
    # cree los permisos, así que se crean aquí primero (la operación es idempotente).
    for configuracion in aplicaciones.get_app_configs():
        create_permissions(configuracion, verbosity=0, using=using)

    apps = apps or aplicaciones
    try:
        Grupo = apps.get_model('auth', 'Group')
        Permiso = apps.get_model('auth', 'Permission')
        Perfil = apps.get_model('cowork', 'Usuario')
        Perfil._meta.get_field('rol')
        Perfil._meta.get_field('cuenta')
    except (LookupError, FieldDoesNotExist):
        return  # Esquema intermedio (migración parcial): se completa en el próximo migrate.

    definicion = {
        GRUPO_ADMINISTRADORES: Permiso.objects.using(using).filter(
            models_q_admin(),
        ),
        GRUPO_MIEMBROS: Permiso.objects.using(using).filter(models_q(PERMISOS_MIEMBROS)),
    }
    grupos = {}
    for nombre, permisos in definicion.items():
        grupo, creado = Grupo.objects.using(using).get_or_create(name=nombre)
        if creado:
            grupo.permissions.set(permisos)
        grupos[nombre] = grupo

    from django.db import DatabaseError

    try:
        with transaction.atomic(using=using):
            sin_grupo = Perfil.objects.using(using).exclude(cuenta__groups__name__in=GRUPOS_DEL_SISTEMA)
            for rol, cuenta_id in sin_grupo.values_list('rol', 'cuenta_id'):
                nombre = GRUPO_ADMINISTRADORES if rol == 'ADMINISTRADOR' else GRUPO_MIEMBROS
                grupos[nombre].user_set.add(cuenta_id)
    except DatabaseError:
        # flush tras revertir migraciones (pruebas): la tabla aún no tiene todas las columnas.
        logger.warning('Permisos: no se asignaron grupos porque el esquema no está al día; ejecuta migrate.')


def models_q(nombres):
    """Filtro Q para una lista de permisos 'app.codename'."""
    from django.db.models import Q

    filtro = Q(pk__in=[])
    for nombre in nombres:
        app, codename = nombre.split('.', 1)
        filtro |= Q(content_type__app_label=app, codename=codename)
    return filtro


def models_q_admin():
    from django.db.models import Q

    return Q(content_type__app_label='cowork') | models_q(PERMISOS_ADMINISTRADORES_AUTH)


def usuario_guardado(sender, instance, raw=False, **kwargs):
    """post_save de Usuario: el grupo sigue al rol (también al cargar fixtures)."""
    from django.contrib.auth import get_user_model

    from .models import Usuario

    if not isinstance(instance, Usuario):
        return
    if raw and not get_user_model().objects.filter(pk=instance.cuenta_id).exists():
        return  # Fixture que trae el perfil antes que su cuenta: post_migrate o el próximo guardado lo asignan.
    asignar_grupo_por_rol(instance)


def grupos_de_cuenta_cambiados(sender, instance, action, reverse, model, pk_set, **kwargs):
    """m2m_changed de Cuenta.groups: el rol sigue al grupo Administradores."""
    if action not in ('post_add', 'post_remove', 'post_clear'):
        return
    if reverse:
        # instance es un Group (por ejemplo, grupo.user_set.set(...)).
        if instance.name != GRUPO_ADMINISTRADORES:
            return
    elif action != 'post_clear' and not Group.objects.filter(
        pk__in=pk_set or (), name=GRUPO_ADMINISTRADORES,
    ).exists():
        return
    sincronizar_roles_con_grupo()
