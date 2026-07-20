from django.shortcuts import render, redirect
from .models import Vehiculo, Marca, Modelo, Empleado, Cargo, Bitacora, Acompanante, Usuario,  Rol, LugarVisita, Mantenimiento
from django.shortcuts import redirect, get_object_or_404 
from django.http import JsonResponse
from django.db.models import Count
from datetime import timedelta, date
from datetime import datetime
from django.contrib.auth import logout
from django.db.models import Sum, Avg, Count


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        try:
            usuario = Usuario.objects.get(username=username, password=password)

            request.session['usuario'] = usuario.username
            request.session['rol'] = usuario.rol.nombre
            request.session['empleado_id'] = usuario.empleado.id_usuario

            return redirect('/dashboard/')

        except Usuario.DoesNotExist:
            return render(request, 'login.html', {'error': 'Usuario o contraseña incorrectos'})

    return render(request, 'login.html')

def dashboard(request):
    if 'usuario' not in request.session:
        return redirect('/')


    usuario = Usuario.objects.get(username=request.session['usuario'])

    return render(request, 'dashboard.html', {'usuario': usuario})

def logout_view(request):
    request.session.flush()
    return redirect('/')    

#-------------------------- Vehiculos

def vehiculos(request):

    if request.method == 'POST':
        modelo_id = request.POST.get('modelo')
        marca_id = request.POST.get('marca')

        Vehiculo.objects.create(
            matricula=request.POST.get('matricula'),
            color=request.POST.get('color'),
            estado=request.POST.get('estado'),
            modelo_id=modelo_id if modelo_id else None,
            marca_id=marca_id if marca_id else None
        )

        return redirect('/vehiculos/')

    lista = Vehiculo.objects.all()
    marcas = Marca.objects.all()
    modelos = Modelo.objects.all()

    return render(request, 'vehiculos.html', {
        'vehiculos': lista,
        'marcas': marcas,
        'modelos': modelos
    })
    

def eliminar_vehiculo(request, id):
    v = get_object_or_404(Vehiculo, id_vehiculo=id)

    v.estado = "Inactivo"   
    v.save()

    return redirect('/vehiculos/')


def editar_vehiculo(request):
    if request.method == 'POST':
        v = Vehiculo.objects.get(id_vehiculo=request.POST['id'])

        v.matricula = request.POST['matricula']
        v.color = request.POST['color']
        v.estado = request.POST['estado']
        v.modelo_id = request.POST.get('modelo')
        v.marca_id = request.POST.get('marca')

        v.save()

    return redirect('/vehiculos/')


def obtener_modelos(request):
    marca_id = request.GET.get('marca_id')

    modelos = Modelo.objects.filter(marca_id=marca_id).values('codigo', 'nombre')

    return JsonResponse(list(modelos), safe=False)


#------------------------------- Conductores
def conductores(request):

    if request.method == 'POST':
        Empleado.objects.create(
            nombre=request.POST['nombre'],
            primerApell=request.POST['apellido'],
            segApell=request.POST.get('segundo_apellido'),
            telefono=request.POST['telefono'],
            licencia=request.POST['licencia'],
            status=request.POST['estado'],
            cargo_id=request.POST['cargo']
        )
        return redirect('/conductores/')

    lista = Empleado.objects.all()
    cargos = Cargo.objects.all()

    return render(request, 'conductores.html', {
        'conductores': lista,
        'cargos': cargos
    })

def eliminar_conductor(request, id):
    c = get_object_or_404(Empleado, id_usuario=id)
    c.status = "Inactivo"
    c.save()
    return redirect('/conductores/')

def editar_conductor(request):
    if request.method == 'POST':
        c = Empleado.objects.get(id_usuario=request.POST['id'])

        c.nombre = request.POST['nombre']
        c.primerApell = request.POST['apellido']
        c.segApell = request.POST.get('segundo_apellido')
        c.licencia = request.POST['licencia']
        c.telefono = request.POST['telefono']
        c.status = request.POST['estado']
        c.cargo_id = request.POST['cargo']

        c.save()

    return redirect('/conductores/')
    
    
def historial_conductor(request, id):
    viajes = Bitacora.objects.filter(conductor_id=id)

    data = []
    for v in viajes:
        data.append(f"{v.fecha_salida} - {v.asunto} - Vehículo: {v.vehiculo.matricula}")

    return JsonResponse(data, safe=False)

def usuarios(request):

    if request.method == 'POST':
        Usuario.objects.create(
            username=request.POST['username'],
            password=request.POST['password'],
            estado=request.POST['estado'],
            rol_id=request.POST['rol'],
            empleado_id=request.POST['empleado']
        )
        return redirect('/usuarios/')

    return render(request, 'usuarios.html', {
        'usuarios': Usuario.objects.all(),
        'roles': Rol.objects.all(),
        'empleados': Empleado.objects.all()
    })
    

def usuarios(request):

    if request.method == 'POST':
        Usuario.objects.create(
            username=request.POST['username'],
            password=request.POST['password'],
            estado=request.POST['estado'],
            rol_id=request.POST['rol'],
            empleado_id=request.POST['empleado']
        )
        return redirect('/usuarios/')

    return render(request, 'usuarios.html', {
        'usuarios': Usuario.objects.all(),
        'roles': Rol.objects.all(),
        'empleados': Empleado.objects.all()
    })
    
def editar_usuario(request):
    if request.method == 'POST':
        u = Usuario.objects.get(id_usuario_login=request.POST['id'])

        u.username = request.POST['username']
        u.estado = request.POST['estado']
        u.rol_id = request.POST['rol']
        u.empleado_id = request.POST['empleado']

        u.save()

    return redirect('/usuarios/')
    
def eliminar_usuario(request, id):
    u = Usuario.objects.get(id_usuario_login=id)
    u.estado = "inactivo"
    u.save()
    return redirect('/usuarios/')


def pre_salida(request):

    if 'empleado_id' not in request.session:
        return redirect('/')

    if request.method == 'POST':

        conductor_id = request.POST['conductor']
        pasajeros = request.POST.getlist('pasajeros')

        if conductor_id in pasajeros:
            conductores = Empleado.objects.filter(status="Activo")
            vehiculos = Vehiculo.objects.filter(estado="Disponible")

            return render(request, 'pre_salida.html', {
                'error': 'El conductor no puede ser un acompañante',
                'bitacoras': Bitacora.objects.filter(
                    fecha_salida__isnull=False,
                    hora_salida__isnull=True,
                    hora_entrada__isnull=True
                ),
                'conductores': conductores,
                'vehiculos': vehiculos,
                'lugares': LugarVisita.objects.all()
            })

        autoriza = Empleado.objects.get(
            id_usuario=request.session['empleado_id']
        )

        bitacora = Bitacora.objects.create(
            conductor_id=conductor_id,
            vehiculo_id=request.POST['vehiculo'],
            fecha_salida=request.POST['fecha'],
            lugar_visita_id=request.POST['lugar'],
            kilometraje_inicial=request.POST['km'],
            asunto=request.POST['asunto'],
            litros_salida=request.POST['litros'],
            autoriza=autoriza
        )

        for p in pasajeros:
            Acompanante.objects.create(
                bitacora=bitacora,
                empleado_id=p
            )

        return redirect('/pre_salida/')

    conductores = Empleado.objects.filter(status="Activo")
    vehiculos = Vehiculo.objects.filter(estado="Disponible")

    return render(request, 'pre_salida.html', {
            'bitacoras': Bitacora.objects.filter(
                fecha_salida__isnull=False,
                hora_salida__isnull=True,
                hora_entrada__isnull=True
            ),
        'conductores': conductores,
        'vehiculos': vehiculos,
        'lugares': LugarVisita.objects.all()
    })
    
def editar_pre_salida(request):
    if request.method == 'POST':
        b = Bitacora.objects.get(numero=request.POST['id'])

        b.conductor_id = request.POST['conductor']
        b.vehiculo_id = request.POST['vehiculo']
        b.fecha_salida = request.POST['fecha']
        b.lugar_visita_id = request.POST['lugar']

        b.save()

    return redirect('/pre_salida/')


def eliminar_pre_salida(request, id):
    b = Bitacora.objects.get(numero=id)
    b.delete()
    return redirect('/pre_salida/')


def salida(request):

    if request.method == 'POST':
        b = Bitacora.objects.get(numero=request.POST['bitacora'])

        b.hora_salida = request.POST['hora']

        b.save()

        if b.vehiculo:
            b.vehiculo.estado = "En uso"
            b.vehiculo.save()

        return redirect('/salida/')

    bitacoras = Bitacora.objects.filter(hora_salida__isnull=True)

    return render(request, 'salida.html', {
        'bitacoras': bitacoras
    })
    

def obtener_acompanantes(request, id):

    acompanantes = Acompanante.objects.filter(bitacora_id=id).values(
        'empleado__id_usuario',
        'empleado__nombre',
        'empleado__primerApell'
    )

    data = []

    for a in acompanantes:
        data.append({
            'id': a['empleado__id_usuario'],
            'nombre': a['empleado__nombre'] + " " + a['empleado__primerApell']
        })

    return JsonResponse(data, safe=False)


def llegada(request):

    if request.method == 'POST':

        b = Bitacora.objects.get(numero=request.POST['bitacora'])

        km_final = int(request.POST['km_final'])
        km_inicial = b.kilometraje_inicial or 0

        fecha_entrada = request.POST['fecha_entrada']
        hora_entrada = request.POST['hora_entrada']

        if km_final < km_inicial:
            return render(request, 'llegada.html', {
                'error': 'El kilometraje final no puede ser menor al inicial',
                'bitacoras': Bitacora.objects.filter(
                    hora_salida__isnull=False,
                    hora_entrada__isnull=True
                ),
                'historial': Bitacora.objects.filter(
                    hora_entrada__isnull=False
                ),
                'datos': request.POST 
            })

        if b.fecha_salida and b.hora_salida:

            try:
                salida = datetime.strptime(
                    f"{b.fecha_salida} {b.hora_salida}",
                    "%Y-%m-%d %H:%M:%S"
                )

                entrada = datetime.strptime(
                    f"{fecha_entrada} {hora_entrada}",
                    "%Y-%m-%d %H:%M"
                )

                if entrada < salida:
                    return render(request, 'llegada.html', {
                        'error': 'La fecha y hora de llegada no puede ser menor a la salida',
                        'bitacoras': Bitacora.objects.filter(
                            hora_salida__isnull=False,
                            hora_entrada__isnull=True
                        ),
                        'historial': Bitacora.objects.filter(
                            hora_entrada__isnull=False
                        ),
                        'datos': request.POST
                    })

            except Exception as e:
                return render(request, 'llegada.html', {
                    'error': 'Error al validar fecha y hora',
                    'bitacoras': Bitacora.objects.filter(
                        hora_salida__isnull=False,
                        hora_entrada__isnull=True
                    ),
                    'historial': Bitacora.objects.filter(
                        hora_entrada__isnull=False
                    ),
                    'datos': request.POST
                })

        km_total = km_final - km_inicial

        b.kilometraje_final = km_final
        b.km_total = km_total
        b.fecha_entrada = fecha_entrada
        b.hora_entrada = hora_entrada
        b.observaciones = request.POST.get('observaciones', '')

        b.save()

        if b.vehiculo:
            b.vehiculo.estado = "Disponible"
            b.vehiculo.save()

        return redirect('/llegada/')

    bitacoras = Bitacora.objects.filter(
        hora_salida__isnull=False,
        hora_entrada__isnull=True
    )

    historial = Bitacora.objects.filter(
        hora_entrada__isnull=False
    )

    return render(request, 'llegada.html', {
        'bitacoras': bitacoras,
        'historial': historial
    })

    


def bitacoras(request):

    tipo = request.GET.get('tipo')
    fecha_str = request.GET.get('fecha')

    bitacoras = Bitacora.objects.all().order_by('-numero')

    if tipo and fecha_str:
        fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()

        if tipo == "dia":
            bitacoras = bitacoras.filter(fecha_salida=fecha)

        elif tipo == "semana":
            inicio = fecha - timedelta(days=fecha.weekday())
            fin = inicio + timedelta(days=6)

            bitacoras = bitacoras.filter(
                fecha_salida__range=(inicio, fin)
            )

        elif tipo == "mes":
            bitacoras = bitacoras.filter(
                fecha_salida__year=fecha.year,
                fecha_salida__month=fecha.month
            )

    ranking = Bitacora.objects.values(
        'vehiculo__marca__nombre',
        'vehiculo__modelo__nombre'
    ).annotate(total=Count('numero')).order_by('-total')

    return render(request, 'bitacoras.html', {
        'bitacoras': bitacoras,
        'ranking': ranking
    })

#busqueda


def buscar_bitacora(request):
    id = request.GET.get('id')

    try:
        b = Bitacora.objects.get(numero=id)

        data = {
            'numero': b.numero,
            'fecha': b.fecha_salida,
            'hora': b.hora_salida,
            'km_inicial': b.kilometraje_inicial,
            'km_final': b.kilometraje_final,
            'asunto': b.asunto,
            'vehiculo': b.vehiculo.matricula,
            'conductor': b.conductor.nombre + " " + b.conductor.primerApell
        }

        return JsonResponse(data)

    except Bitacora.DoesNotExist:
        return JsonResponse({'error': 'No encontrada'})
    


def logout_view(request):
    logout(request)
    return redirect('/')


def reportes(request):

    hoy = date.today()
    semana = hoy - timedelta(days=7)
    mes = hoy.replace(day=1)

    # CONTADORES
    diarios = Bitacora.objects.filter(fecha_salida=hoy).count()
    semanales = Bitacora.objects.filter(fecha_salida__gte=semana).count()
    mensuales = Bitacora.objects.filter(fecha_salida__gte=mes).count()

    # KM
    total_km = Bitacora.objects.aggregate(
        total=Sum('km_total')
    )['total'] or 0

    promedio_km = Bitacora.objects.aggregate(
        avg=Avg('km_total')
    )['avg'] or 0

    # ESTADO VIAJES
    completados = Bitacora.objects.filter(
        hora_entrada__isnull=False
    ).count()

    pendientes = Bitacora.objects.filter(
        hora_entrada__isnull=True
    ).count()

    # VIAJES ÚLTIMOS 7 DÍAS 
    dias = []
    datos = []

    for i in range(6, -1, -1):
        dia = hoy - timedelta(days=i)
        total = Bitacora.objects.filter(fecha_salida=dia).count()

        dias.append(dia.strftime("%d/%m"))
        datos.append(total)

    return render(request, 'reportes.html', {
        'diario': diarios,
        'semanal': semanales,
        'mensual': mensuales,
        'total_km': total_km,
        'promedio_km': round(promedio_km, 2),
        'completados': completados,
        'pendientes': pendientes,
        'dias': dias,
        'datos': datos
    })
    
    

def mantenimiento(request):

    if request.method == 'POST':
        vehiculo_id = request.POST['vehiculo']

        m = Mantenimiento.objects.create(
            fecha=request.POST['fecha'],
            descripcion=request.POST.get('descripcion'),
            observaciones=request.POST.get('observaciones'),
            vehiculo_id=vehiculo_id
        )

        #CAMBIAR ESTADO
        vehiculo = Vehiculo.objects.get(id_vehiculo=vehiculo_id)
        vehiculo.estado = "Mantenimiento"
        vehiculo.save()

        return redirect('/mantenimiento/')

    lista = Mantenimiento.objects.all()
    vehiculos = Vehiculo.objects.filter(estado="Disponible")

    return render(request, 'mantenimiento.html', {
        'mantenimientos': lista,
        'vehiculos': vehiculos
    })


def finalizar_mantenimiento(request, id):
    m = get_object_or_404(Mantenimiento, codigo=id)

    vehiculo = m.vehiculo
    vehiculo.estado = "Disponible"
    vehiculo.save()

    m.delete()

    return redirect('/mantenimiento/')



def api_reportes(request):

    hoy = date.today()
    semana = hoy - timedelta(days=7)
    mes = hoy.replace(day=1)

    diario = Bitacora.objects.filter(fecha_salida=hoy).count()
    semanal = Bitacora.objects.filter(fecha_salida__gte=semana).count()
    mensual = Bitacora.objects.filter(fecha_salida__gte=mes).count()

    total_km = Bitacora.objects.aggregate(
        total=Sum('km_total')
    )['total'] or 0

    promedio_km = Bitacora.objects.aggregate(
        avg=Avg('km_total')
    )['avg'] or 0

    completados = Bitacora.objects.filter(
        hora_entrada__isnull=False
    ).count()

    pendientes = Bitacora.objects.filter(
        hora_entrada__isnull=True
    ).count()

    # GRÁFICA
    dias = []
    datos = []

    for i in range(6, -1, -1):
        dia = hoy - timedelta(days=i)
        total = Bitacora.objects.filter(fecha_salida=dia).count()

        dias.append(dia.strftime("%d/%m"))
        datos.append(total)

    return JsonResponse({
        "diario": diario,
        "semanal": semanal,
        "mensual": mensual,
        "total_km": total_km,
        "promedio_km": round(promedio_km, 2),
        "completados": completados,
        "pendientes": pendientes,
        "dias": dias,
        "datos": datos
    })
    
from django.http import JsonResponse
import json

def crear_lugar(request):
    if request.method == "POST":
        data = json.loads(request.body)

        nombre = data.get("nombre", "").strip()
        calle = data.get("calle", "").strip()
        numero = data.get("numero", "").strip()
        colonia = data.get("colonia", "").strip()

        if not nombre:
            return JsonResponse({"success": False, "error": "El nombre es obligatorio"})
        if not calle:
            return JsonResponse({"success": False, "error": "La calle es obligatoria"})
        if not numero:
            return JsonResponse({"success": False, "error": "El número es obligatorio"})
        if not colonia:
            return JsonResponse({"success": False, "error": "La colonia es obligatoria"})

        lugar = LugarVisita.objects.create(
            nombre=nombre,
            dirCalle=calle,
            dirNumero=numero,
            dirColonia=colonia
        )

        return JsonResponse({
            "success": True,
            "id": lugar.codigo,
            "nombre": lugar.nombre
        })

    return JsonResponse({"success": False})