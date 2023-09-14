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


"""
class GroupSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Group
        fields = ['url', 'name']
"""