from cowork import views
from django.conf import settings
from cowork.swagger import GeneradorEsquemaCowork
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

# Documentación automática de la API (drf-yasg): Swagger UI, ReDoc y el esquema OpenAPI.
# Se genera leyendo los ViewSets, serializers y rutas de cowork/urls.py.
vista_esquema = get_schema_view(
    openapi.Info(
        title='API Plataforma Coworking',
        default_version='v1',
        description=(
            'API REST para gestionar sedes, tipos de espacio, espacios, usuarios y reservas.\n\n'
            'La autenticación es por sesión de Django: inicie sesión en /login/ (o con el botón '
            '"Django Login" de Swagger) y luego pruebe los endpoints con "Try it out".'
        ),
        contact=openapi.Contact(name=settings.API_CONTACTO_NOMBRE, email=settings.API_CONTACTO_CORREO),
    ),
    public=True,
    generator_class=GeneradorEsquemaCowork,
    permission_classes=[permissions.AllowAny],
)

# Django invoca este ViewSet con la excepción cuando ninguna ruta coincide.
handler404 = views.Error404ViewSet.as_view({
    metodo: 'retrieve' for metodo in views.Error404ViewSet.http_method_names
})

# PermissionRequiredMixin / PermissionDenied con sesión iniciada: página 403 propia.
handler403 = views.error_403

urlpatterns = [
    path('admin/', admin.site.urls),

    # URL's de autenticación de Django, como indica la guía.
    path('accounts/', include('django.contrib.auth.urls')),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('registro/', views.registro, name='registro'),

    # Documentación de la API con drf-yasg.
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', vista_esquema.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', vista_esquema.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', vista_esquema.with_ui('redoc', cache_timeout=0), name='schema-redoc'),

    # Van al final: /ingresar/ y /salir/ conservan los nombres 'login' y 'logout'.
    path('', include('cowork.urls')),
]
