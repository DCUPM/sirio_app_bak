from rest_framework import serializers
from main.models import User


# Serializer to Get User Details using Django Token Authentication
class UserSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = User
        fields = ['url', 'nombre', 'apellidos', 'dni_nie_pasaporte', 'email', 'password',
                  'fecha_nacimiento', 'hogar', 'tipo', ]
        write_only_fields = ['password', ]
        read_only_fields = ['id', ]

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            nombre=validated_data['nombre'],
            apellidos=validated_data['apellidos'],
            dni_nie_pasaporte=validated_data['dni_nie_pasaporte'],
            fecha_nacimiento=validated_data['fecha_nacimiento'],
            hogar=validated_data['hogar'],
            tipo=validated_data['tipo'],
        )
        user.set_password(validated_data['password'])
        user.save()
        return user

    def update(self, instance, validated_data):
        # Actualiza los campos de usuario que no son la contraseña
        instance.nombre = validated_data.get('nombre', instance.nombre)
        instance.apellidos = validated_data.get('apellidos', instance.apellidos)
        instance.dni_nie_pasaporte = validated_data.get('dni_nie_pasaporte', instance.dni_nie_pasaporte)
        instance.email = validated_data.get('email', instance.email)
        instance.fecha_nacimiento = validated_data.get('fecha_nacimiento', instance.fecha_nacimiento)
        instance.hogar = validated_data.get('hogar', instance.hogar)
        instance.tipo = validated_data.get('tipo', instance.tipo)
        instance.save()

        # Actualiza la contraseña si se proporciona
        password = validated_data.get('password', None)
        if password is not None:
            instance.set_password(password)
            instance.save()

        return instance


"""
class GroupSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Group
        fields = ['url', 'name']
"""