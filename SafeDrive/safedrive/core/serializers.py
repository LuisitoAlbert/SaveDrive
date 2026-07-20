from rest_framework import serializers
from .models import *
from .models import LugarVisita

class LugarVisitaSerializer(serializers.ModelSerializer):
    class Meta:
        model = LugarVisita
        fields = '__all__'

class VehiculoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehiculo
        fields = '__all__'


class EmpleadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Empleado
        fields = '__all__'


class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = '__all__'


class BitacoraSerializer(serializers.ModelSerializer):
    conductor_nombre = serializers.SerializerMethodField()

    class Meta:
        model = Bitacora
        fields = '__all__'

    def get_conductor_nombre(self, obj):
        return f"{obj.conductor.id_usuario} - {obj.conductor.nombre} {obj.conductor.primerApell} {obj.conductor.segApell}"


class AcompananteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Acompanante
        fields = '__all__'