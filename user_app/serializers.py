from dj_rest_auth.serializers import UserDetailsSerializer
from rest_framework import serializers

from .models import UserProfile, Task, Event, NormalTask, PunctualTask, TaskAssignment, Objective


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'


class TaskAssignmentSerializer(serializers.ModelSerializer):
    user_id = serializers.PrimaryKeyRelatedField(source='user', read_only=True)
    task_id = serializers.PrimaryKeyRelatedField(source='task', read_only=True)
    objective_id = serializers.PrimaryKeyRelatedField(source='objective', read_only=True)

    class Meta:
        model = TaskAssignment
        fields = ['user_id', 'task_id', 'objective_id', 'assignment_date', 'completion_date']


class TaskSerializer(serializers.ModelSerializer):
    users = TaskAssignmentSerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'cabecera', 'cuerpo', 'fecha', 'puntos', 'estado', 'users']


class NormalTaskSerializer(serializers.ModelSerializer):
    users = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = NormalTask
        fields = ['id', 'cabecera', 'cuerpo', 'fecha', 'puntos', 'estado', 'users', 'periodicidad']


class PunctualTaskSerializer(serializers.ModelSerializer):
    users = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = PunctualTask
        fields = ['id', 'cabecera', 'cuerpo', 'fecha', 'puntos', 'estado', 'users', 'fecha_fin', 'ubicacion']


class EventSerializer(serializers.ModelSerializer):
    users = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Event
        fields = ['id', 'cabecera', 'cuerpo', 'fecha', 'puntos', 'estado', 'users', 'fecha_fin', 'limite_integrantes',
                  'ubicacion']


class UserSerializer(UserDetailsSerializer):
    profile = UserProfileSerializer(source="userprofile")
    date_joined = serializers.DateTimeField(read_only=True)

    class Meta(UserDetailsSerializer.Meta):
        fields = UserDetailsSerializer.Meta.fields + ('profile', 'date_joined')

    def update(self, instance, validated_data):
        userprofile_serializer = self.fields['profile']
        userprofile_instance = instance.userprofile
        userprofile_data = validated_data.pop('userprofile', {})

        # to access the 'company_name' field in here
        # company_name = userprofile_data.get('company_name')

        # update the userprofile fields
        userprofile_serializer.update(userprofile_instance, userprofile_data)

        instance = super().update(instance, validated_data)
        return instance


class ObjectiveSerializer(serializers.ModelSerializer):
    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Objective
        fields = ['id', 'user', 'nombre', 'descripcion', 'fecha_inicio', 'fecha_fin', 'tasks', 'estado']
