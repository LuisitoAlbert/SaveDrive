from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter
from .api_views import *

router = DefaultRouter()
router.register(r'vehiculos', VehiculoViewSet)
router.register(r'empleados', EmpleadoViewSet)
router.register(r'bitacoras', BitacoraViewSet)
router.register(r'acompanantes', AcompananteViewSet)
router.register(r'lugares', LugarVisitaViewSet)

urlpatterns = [

    # API ROUTER
    path('api/', include(router.urls)),

    # LOGIN API
    path('api/login/', login_api),
    path('api/registrar_salida/', registrar_salida_api),
    path('api/registrar_llegada/', registrar_llegada_api),
    path('api/ranking/', ranking_api),
    path('api/reportes/', views.api_reportes),

    # WEB
    path('', views.login_view),
    path('dashboard/', views.dashboard),
    path('vehiculos/', views.vehiculos),
    path('vehiculos/eliminar/<int:id>/', views.eliminar_vehiculo),
    path('vehiculos/editar/', views.editar_vehiculo, name='editar_vehiculo'),
    path('obtener-modelos/', views.obtener_modelos),
    path('conductores/', views.conductores),
    path('conductores/eliminar/<int:id>/', views.eliminar_conductor),
    path('conductores/editar/', views.editar_conductor),
    path('conductores/historial/<int:id>/', views.historial_conductor),
    path('usuarios/', views.usuarios),
    path('usuarios/editar/', views.editar_usuario),
    path('usuarios/eliminar/<int:id>/', views.eliminar_usuario),
    path('pre_salida/', views.pre_salida),
    path('pre_salida/editar/', views.editar_pre_salida),
    path('pre_salida/eliminar/<int:id>/', views.eliminar_pre_salida),
    path('salida/', views.salida),
    path('salida/acompanantes/<int:id>/', views.obtener_acompanantes),
    path('llegada/', views.llegada),
    path('obtener_acompanantes/<int:id>/', views.obtener_acompanantes),
    path('bitacoras/', views.bitacoras),
    path('buscar_bitacora/', views.buscar_bitacora),
    path('logout/', views.logout_view),
    path('reportes/', views.reportes),
    path('mantenimiento/', views.mantenimiento),
    path('mantenimiento/finalizar/<int:id>/', views.finalizar_mantenimiento),
    path('crear-lugar/', views.crear_lugar),
]