from dj_rest_auth.registration.serializers import RegisterSerializer
from dj_rest_auth.serializers import LoginSerializer
from rest_framework import serializers


class NewRegisterSerializer(RegisterSerializer):
    nombre = serializers.CharField()
    apellidos = serializers.CharField()


class NewLoginSerializer(LoginSerializer):
    pass
