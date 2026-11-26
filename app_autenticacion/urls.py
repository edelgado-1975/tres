from django.urls import path

from . import views

urlpatterns = [
    path('', views.autenticacion, name='pagina_principal'),
    path('autenticacion/', views.autenticacion, name='autenticacion'),
    path('inicio/', views.inicio, name='inicio'),
    path('cerrar-sesion/', views.cerrar_sesion, name='cerrar_sesion'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('vendedor-dashboard/', views.vendedor_dashboard, name='vendedor_dashboard'),
    path('cliente-dashboard/', views.cliente_dashboard, name='cliente_dashboard'),
    path(
        'usuarios/',
        views.solo_con_permiso_de_ver_usuarios,
        name='solo_con_permiso_de_ver_usuarios',
    ),
]