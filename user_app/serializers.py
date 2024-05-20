from dj_rest_auth.serializers import UserDetailsSerializer
from rest_framework import serializers

from .models import UserProfile, Task, Event, NormalTask, PunctualTask, TaskAssignment


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'


class TaskSerializer(serializers.ModelSerializer):
    users = serializers.StringRelatedField(many=True)

    class Meta:
        model = Task
        fields = ['id', 'cabecera', 'cuerpo', 'fecha', 'puntos', 'estado', 'users']


class NormalTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = NormalTask
        fields = '__all__'


class PunctualTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = PunctualTask
        fields = '__all__'


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = '__all__'


class TaskAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskAssignment
        fields = '__all__'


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
