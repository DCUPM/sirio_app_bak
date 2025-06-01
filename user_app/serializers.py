from dj_rest_auth.serializers import UserDetailsSerializer
from django.utils import timezone
from rest_framework import serializers

from user_app.models import UserProfile, Task, Event, NormalTask, PunctualTask, TaskAssignment, Objective, Proposal, \
    UserProfileProposal, Overseer


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'


class OverseerSerializer(serializers.ModelSerializer):
    normal_user_id = serializers.PrimaryKeyRelatedField(source='normal_user', read_only=True)
    staff_user_id = serializers.PrimaryKeyRelatedField(source='staff_user', read_only=True)

    class Meta:
        model = Overseer
        fields = ['id', 'normal_user_id', 'staff_user_id']


class TaskAssignmentSerializer(serializers.ModelSerializer):
    user_id = serializers.PrimaryKeyRelatedField(source='user', read_only=True)
    task_id = serializers.PrimaryKeyRelatedField(source='task', read_only=True)
    objective_id = serializers.PrimaryKeyRelatedField(source='objective', read_only=True,
                                                      allow_null=True, allow_empty=True)
    assignment_date = serializers.DateField(required=True, allow_null=True)  # Explicit handling
    # allow_null is set to true to avoid a serialization problem that may have to do with migration default values
    # this problem may happen even if the field in the database is guaranted to NEVER be null or blank.
    deliver_date = serializers.DateField(required=False, allow_null=True)
    completion_date = serializers.DateField(required=False, allow_null=True)
    rejection_reason = serializers.CharField(required=False, allow_null=True)

    class Meta:
        model = TaskAssignment
        fields = ['user_id', 'task_id', 'objective_id', 'assignment_date', 'deliver_date', 'completion_date',
                  'rejection_reason', ]


class TaskSerializer(serializers.ModelSerializer):
    users = TaskAssignmentSerializer(many=True, read_only=True)
    creation_user = serializers.PrimaryKeyRelatedField(read_only=True)
    modification_user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'objective', 'cabecera', 'cuerpo', 'puntos', 'estado', 'users',
                  'creation_date', 'creation_user', 'modification_date', 'modification_user']

    def create(self, validated_data):
        request = self.context.get('request', None)
        if request and hasattr(request, 'user'):
            validated_data['creation_user'] = request.user
            validated_data['creation_date'] = timezone.now()
        return super().create(validated_data)

    def update(self, instance, validated_data):
        request = self.context.get('request', None)
        if request and hasattr(request, 'user'):
            validated_data['modification_user'] = request.user
            validated_data['modification_date'] = timezone.now()
        return super().update(instance, validated_data)

    def to_representation(self, instance):
        representation = super().to_representation(instance)

        # Convert creation_date and modification_date to local time
        if instance.creation_date:
            representation['creation_date'] = timezone.localtime(instance.creation_date).isoformat()

        if instance.modification_date:
            representation['modification_date'] = timezone.localtime(instance.modification_date).isoformat()

        return representation


class NormalTaskSerializer(TaskSerializer):
    class Meta:
        model = NormalTask
        fields = ['id', 'objective', 'cabecera', 'cuerpo', 'puntos', 'estado', 'users', 'periodicidad',
                  'creation_date', 'creation_user', 'modification_date', 'modification_user']


class PunctualTaskSerializer(TaskSerializer):
    class Meta:
        model = PunctualTask
        fields = ['id', 'objective', 'cabecera', 'cuerpo', 'fecha_inicio', 'puntos', 'estado', 'users', 'fecha_fin',
                  'ubicacion', 'creation_date', 'creation_user', 'modification_date', 'modification_user']


class EventSerializer(TaskSerializer):
    class Meta:
        model = Event
        fields = ['id', 'objective', 'cabecera', 'cuerpo', 'fecha_inicio', 'puntos', 'estado', 'users', 'fecha_fin',
                  'limite_integrantes', 'ubicacion', 'creation_date', 'creation_user', 'modification_date',
                  'modification_user']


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
    creation_user = serializers.PrimaryKeyRelatedField(read_only=True)
    modification_user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Objective
        fields = ['id', 'nombre', 'descripcion', 'fecha_inicio', 'fecha_fin', 'tasks', 'estado',
                  'creation_date', 'creation_user', 'modification_date', 'modification_user']

    def create(self, validated_data):
        request = self.context.get('request', None)
        if request and hasattr(request, 'user'):
            validated_data['creation_user'] = request.user
            validated_data['creation_date'] = timezone.now()
        return super().create(validated_data)

    def update(self, instance, validated_data):
        request = self.context.get('request', None)
        if request and hasattr(request, 'user'):
            validated_data['modification_user'] = request.user
            validated_data['modification_date'] = timezone.now()
        return super().update(instance, validated_data)

    def to_representation(self, instance):
        representation = super().to_representation(instance)

        # Convert creation_date and modification_date to local time
        if instance.creation_date:
            representation['creation_date'] = timezone.localtime(instance.creation_date).isoformat()

        if instance.modification_date:
            representation['modification_date'] = timezone.localtime(instance.modification_date).isoformat()

        return representation


class ProposalSerializer(serializers.ModelSerializer):
    creation_user = serializers.HiddenField(default=serializers.CurrentUserDefault())
    modification_user = serializers.HiddenField(default=None, allow_null=True)

    class Meta:
        model = Proposal
        fields = '__all__'
        read_only_fields = ['id', 'creation_date', 'modification_date']

    def create(self, validated_data):
        validated_data['status'] = Proposal.StatusChoices.PENDING
        request = self.context.get('request', None)
        if request and hasattr(request, 'user'):
            validated_data['creation_user'] = request.user
            validated_data['creation_date'] = timezone.now()
        return super().create(validated_data)

    def update(self, instance, validated_data):
        request = self.context.get('request', None)
        if request and hasattr(request, 'user'):
            validated_data['modification_user'] = request.user
            validated_data['modification_date'] = timezone.now()
        return super().update(instance, validated_data)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        if instance.creation_date:
            representation['creation_date'] = timezone.localtime(instance.creation_date).isoformat()
        if instance.modification_date:
            representation['modification_date'] = timezone.localtime(instance.modification_date).isoformat()
        return representation


class UserProfileProposalSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfileProposal
        fields = '__all__'
        read_only_fields = ['id', 'user', 'profile_picture'] # Will leave the id in here for non-update proposal data policy

    def create(self, validated_data):
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            validated_data['user'] = request.user
        return super().create(validated_data)

class SimpleErrorSerializer(serializers.Serializer):
    error = serializers.CharField()