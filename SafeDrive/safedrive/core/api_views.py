from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Count
from .models import *
from .serializers import *
from django.views.decorators.csrf import csrf_exempt



from rest_framework import viewsets
from .models import Vehiculo, Empleado, Bitacora, Acompanante, LugarVisita
from .serializers import *

class VehiculoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Vehiculo.objects.all()
    serializer_class = VehiculoSerializer

class EmpleadoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Empleado.objects.all()
    serializer_class = EmpleadoSerializer

class BitacoraViewSet(viewsets.ModelViewSet):
    queryset = Bitacora.objects.all()
    serializer_class = BitacoraSerializer

class AcompananteViewSet(viewsets.ModelViewSet):
    queryset = Acompanante.objects.all()
    serializer_class = AcompananteSerializer

class LugarVisitaViewSet(viewsets.ModelViewSet):
    queryset = LugarVisita.objects.all()
    serializer_class = LugarVisitaSerializer
    
    
from django.http import JsonResponse
from .models import Usuario
import json

@csrf_exempt
def login_api(request):

    if request.method == 'GET':
        return JsonResponse({'mensaje': 'Usa POST'})

    if request.method == 'POST':
        try:
            import json
            data = json.loads(request.body)

            username = data.get('username')
            password = data.get('password')

            user = Usuario.objects.get(
                username=username,
                password=password
            )

            if user.rol.nombre.lower() != "operador":
                return JsonResponse({
                    'success': False,
                    'error': 'Acceso solo para operadores'
                })

            return JsonResponse({
                'success': True,
                'usuario': user.username,
                'empleado_id': user.empleado.id_usuario,
                'rol': user.rol.nombre
            })

        except Usuario.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Usuario o contraseña incorrectos'
            })
            

@api_view(['POST'])
def registrar_salida_api(request):

    bitacora_id = request.data.get('bitacora')
    hora = request.data.get('hora')

    try:
        b = Bitacora.objects.get(numero=bitacora_id)

        if b.hora_salida:
            return Response({
                "success": False,
                "error": "La salida ya fue registrada"
            })

        b.hora_salida = hora
        b.save()

        if b.vehiculo:
            b.vehiculo.estado = "En uso"
            b.vehiculo.save()

        return Response({
            "success": True,
            "mensaje": "Salida registrada correctamente"
        })

    except Bitacora.DoesNotExist:
        return Response({
            "success": False,
            "error": "Bitácora no encontrada"
        })
        
@api_view(['POST'])
def registrar_llegada_api(request):

    bitacora_id = request.data.get('bitacora')
    km_final = request.data.get('km_final')
    fecha = request.data.get('fecha_entrada')
    hora = request.data.get('hora_entrada')
    observaciones = request.data.get('observaciones')

    try:
        b = Bitacora.objects.get(numero=bitacora_id)

        if not b.hora_salida:
            return Response({
                "success": False,
                "error": "Primero debes registrar la salida"
            })

        if b.hora_entrada:
            return Response({
                "success": False,
                "error": "La llegada ya fue registrada"
            })

        km_inicial = b.kilometraje_inicial or 0

        if int(km_final) < km_inicial:
            return Response({
                "success": False,
                "error": "El km final no puede ser menor"
            })

        km_total = int(km_final) - km_inicial

        b.kilometraje_final = km_final
        b.km_total = km_total
        b.fecha_entrada = fecha
        b.hora_entrada = hora
        b.observaciones = observaciones
        b.save()

        if b.vehiculo:
            b.vehiculo.estado = "Disponible"
            b.vehiculo.save()

        return Response({
            "success": True,
            "mensaje": "Llegada registrada correctamente"
        })

    except Bitacora.DoesNotExist:
        return Response({
            "success": False,
            "error": "Bitácora no encontrada"
        })
        

@api_view(['GET'])
def ranking_api(request):
    data = Bitacora.objects.values(
        'vehiculo__matricula'
    ).annotate(total=Count('numero')).order_by('-total')

    return Response([
        {
            "vehiculo": r["vehiculo__matricula"],
            "total": r["total"]
        } for r in data
    ])
    
