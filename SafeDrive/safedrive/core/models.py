from django.db import models

#ROLES
class Rol(models.Model):
    id_rol = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50)

    class Meta:
        db_table = 'roles'



#DEPARTAMENTO 
class Departamento(models.Model):
    numero = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50, null=True, blank=True)

    class Meta:
        db_table = 'departamento'


#CARGO
class Cargo(models.Model):
    id_cargo = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50, null=True, blank=True)

    departamento = models.ForeignKey(
        Departamento,
        on_delete=models.CASCADE,
        db_column='departamento',
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'cargo'


#EMPLEADO
class Empleado(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50, null=True, blank=True)
    primerApell = models.CharField(max_length=50, null=True, blank=True)
    segApell = models.CharField(max_length=50, null=True, blank=True)
    telefono = models.CharField(max_length=20, null=True, blank=True)
    licencia = models.CharField(max_length=30, null=True, blank=True)
    status = models.CharField(max_length=20, null=True, blank=True)

    cargo = models.ForeignKey(
        Cargo,
        on_delete=models.CASCADE,
        db_column='cargo',
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'empleados'


#USUARIOS 
class Usuario(models.Model):
    id_usuario_login = models.AutoField(primary_key=True)
    username = models.CharField(max_length=50)
    password = models.CharField(max_length=255)
    estado = models.CharField(max_length=10, null=True, blank=True)

    rol = models.ForeignKey(Rol, on_delete=models.CASCADE, db_column='id_rol')
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE, db_column='id_empleado')

    class Meta:
        db_table = 'usuarios'


#MARCA
class Marca(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50)

    class Meta:
        db_table = 'marca'

    def __str__(self):
        return self.nombre


#MODELO
class Modelo(models.Model):
    codigo = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50, null=True, blank=True)
    anio = models.IntegerField(db_column='año', null=True, blank=True)
    marca = models.ForeignKey(Marca, on_delete=models.CASCADE, db_column='marca')

    class Meta:
        db_table = 'modelo'

    def __str__(self):
        return self.nombre


#VEHICULO
class Vehiculo(models.Model):
    id_vehiculo = models.AutoField(primary_key=True)
    matricula = models.CharField(max_length=20)
    estado = models.CharField(max_length=20, null=True, blank=True)
    color = models.CharField(max_length=20, null=True, blank=True)

    modelo = models.ForeignKey(Modelo, on_delete=models.CASCADE, db_column='modelo', null=True, blank=True)
    marca = models.ForeignKey(Marca, on_delete=models.CASCADE, db_column='marca', null=True, blank=True)

    class Meta:
        db_table = 'vehiculo'


#LUGAR VISITA
class LugarVisita(models.Model):
    codigo = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=30, null=True, blank=True)
    dirCalle = models.CharField(max_length=30, null=True, blank=True)
    dirNumero = models.CharField(max_length=20, null=True, blank=True)
    dirColonia = models.CharField(max_length=30, null=True, blank=True)

    class Meta:
        db_table = 'lugar_visita'


#BITACORA
class Bitacora(models.Model):
    numero = models.AutoField(primary_key=True)
    fecha_entrada = models.DateField(null=True, blank=True)
    hora_entrada = models.TimeField(null=True, blank=True)
    observaciones = models.TextField(null=True, blank=True)
    asunto = models.CharField(max_length=200, null=True, blank=True)
    kilometraje_inicial = models.IntegerField(null=True, blank=True)
    litros_salida = models.CharField(max_length=10, null=True, blank=True)
    kilometraje_final = models.IntegerField(null=True, blank=True)
    km_total = models.IntegerField(null=True, blank=True)

    conductor = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='conductor', db_column='conductor', null=True, blank=True)
    responsable = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='responsable', db_column='responsable', null=True, blank=True)
    autoriza = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='autoriza', db_column='autoriza', null=True, blank=True)

    vehiculo = models.ForeignKey(Vehiculo, on_delete=models.CASCADE, db_column='vehiculo', null=True, blank=True)
    lugar_visita = models.ForeignKey(LugarVisita, on_delete=models.CASCADE, db_column='lugar_visita', null=True, blank=True)

    fecha_salida = models.DateField(null=True, blank=True)
    hora_salida = models.TimeField(null=True, blank=True)

    class Meta:
        db_table = 'bitacora'


#ACOMPAÑANTES
class Acompanante(models.Model):
    bitacora = models.ForeignKey(Bitacora, on_delete=models.CASCADE, db_column='bitacora')
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE, db_column='empleado')

    class Meta:
        db_table = 'acompanantes'
        unique_together = ('bitacora', 'empleado')


#MANTENIMIENTO
class Mantenimiento(models.Model):
    codigo = models.AutoField(primary_key=True)
    fecha = models.DateField()
    descripcion = models.TextField(null=True, blank=True)
    observaciones = models.TextField(null=True, blank=True)

    vehiculo = models.ForeignKey(Vehiculo, on_delete=models.CASCADE, db_column='vehiculo')

    class Meta:
        db_table = 'mantenimiento'
        
        