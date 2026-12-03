from cowork import views
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

# Django invoca este ViewSet con la excepción cuando ninguna ruta coincide.
handler404 = views.Error404ViewSet.as_view({
    metodo: 'retrieve' for metodo in views.Error404ViewSet.http_method_names
})

urlpatterns = [
    path('admin/', admin.site.urls),

    # URL's de autenticación de Django, como indica la guía.
    path('accounts/', include('django.contrib.auth.urls')),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('registro/', views.registro, name='registro'),

    # Van al final: /ingresar/ y /salir/ conservan los nombres 'login' y 'logout'.
    path('', include('cowork.urls')),
]
