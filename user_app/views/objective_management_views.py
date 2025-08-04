import traceback

from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiExample, OpenApiResponse, OpenApiParameter, extend_schema, inline_serializer
from rest_framework import generics
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.test import APIRequestFactory

from user_app.serializers import *
from user_app.utils import *

from user_app.views.task_management_views import AssignTaskView, UnassignTaskView

class ListObjectiveView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    @extend_schema(
        summary="List objectives with tasks and users",
        description=(
                "Returns objectives and their related tasks. "
                "For non-staff users, results are restricted to objectives that have tasks assigned to them. "
                "Staff users can list all objectives.\n\n"
                "**Users field behavior**:\n"
                "- When `show_profile=false` (default), `users` is a list of user IDs.\n"
                "- When `show_profile=true`, `users` is an object mapping `user_id -> user profile` "
                "(serialized according to your `UserProfileSerializer`)."
        ),
        parameters=[
            OpenApiParameter(
                name="user_id",
                type=OpenApiTypes.INT,
                location="query",  # OpenApiParameter.QUERY to avoid warning
                description="If provided (typically for staff), restrict objectives to those where this user has assignments.",
                required=False
            ),
            OpenApiParameter(
                name="objective_id",
                type=OpenApiTypes.INT,
                location="query",  # OpenApiParameter.QUERY to avoid warning
                description="Filter by a specific objective ID.",
                required=False
            ),
            OpenApiParameter(
                name="show_profile",
                type=OpenApiTypes.BOOL,
                location="query",  # OpenApiParameter.QUERY to avoid warning
                description="If true, `users` becomes a map user_id -> user profile. Default: false.",
                required=False
            ),
        ],
        responses={
            200: OpenApiResponse(
                description=(
                        "List of objectives. The `users` field can be either a list of user IDs (default) or a map "
                        "`user_id -> profile` when `show_profile=true`."
                ),
                # Schema base (users como lista de IDs). Para show_profile=true, ver ejemplo adicional.
                response=inline_serializer(
                    name="ObjectiveListItem",
                    many=True,
                    fields={
                        "id": serializers.IntegerField(),
                        "nombre": serializers.CharField(),
                        "descripcion": serializers.CharField(allow_null=True, required=False),
                        # Campos de auditoría SOLO en respuesta (no en request de esta operación de listado)
                        "creation_user": serializers.IntegerField(),
                        "creation_date": serializers.DateTimeField(),
                        "modification_user": serializers.IntegerField(allow_null=True, required=False),
                        "modification_date": serializers.DateTimeField(allow_null=True, required=False),
                        "tasks": serializers.ListField(child=serializers.IntegerField()),
                        # Variante por defecto: lista de IDs de usuario
                        "users": serializers.ListField(child=serializers.IntegerField()),
                    }
                ),
                examples=[
                    OpenApiExample(
                        name="OK - users as list of IDs (show_profile=false)",
                        summary="Default response where `users` is a list of user IDs",
                        value=[
                            {
                                "id": 3,
                                "nombre": "Objetivo Matemáticas",
                                "descripcion": "Repaso de álgebra",
                                "creation_user": 2,
                                "creation_date": "2025-06-01T09:30:00Z",
                                "modification_user": None,
                                "modification_date": None,
                                "tasks": [10, 11, 12],
                                "users": [5, 6, 9]
                            }
                        ],
                        response_only=True,
                        status_codes=["200"]
                    ),
                    OpenApiExample(
                        name="OK - users as profile map (show_profile=true)",
                        summary="Response where `users` is a map user_id -> profile",
                        value=[
                            {
                                "id": 3,
                                "nombre": "Objetivo Matemáticas",
                                "descripcion": "Repaso de álgebra",
                                "creation_user": 2,
                                "creation_date": "2025-06-01T09:30:00Z",
                                "modification_user": None,
                                "modification_date": None,
                                "tasks": [10, 11, 12],
                                "users": {
                                    "5": {
                                        "id": 5,
                                        "nombre": "Ana",
                                        "apellidos": "García",
                                        "dni_nie_pasaporte": "68993448A",
                                        "fecha_nacimiento": "2000-10-01",
                                        "profile_picture": None,
                                        "hogar": 1,
                                        "tipo": 0,
                                        "user": 5,
                                        "overseers": [
                                            12
                                        ]
                                    },
                                    "6": {
                                        "id": 6,
                                        "nombre": "Luis",
                                        "apellidos": "Pérez",
                                        "dni_nie_pasaporte": "56751179J",
                                        "fecha_nacimiento": "2001-01-01",
                                        "profile_picture": None,
                                        "hogar": 0,
                                        "tipo": 1,
                                        "user": 6,
                                        "overseers": [
                                            12
                                        ]
                                    }
                                }
                            }
                        ],
                        response_only=True,
                        status_codes=["200"]
                    ),
                ]
            ),
            400: OpenApiResponse(
                description="Bad request (e.g., invalid filters or internal error).",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Generic error",
                        value={"error": "An error occurred"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            ),
        },
        operation_id="listObjectives"
    )
    def get(self, request):
        try:
            user = request.user
            user_id = request.query_params.get('user_id', None)
            objective_id = request.query_params.get('objective_id', None)
            show_profile = request.query_params.get('show_profile', 'false').lower() == 'true'

            if not user.is_staff:
                task_assignments = TaskAssignment.objects.filter(user=request.user)
                objective_ids = task_assignments.values_list('task__objective_id', flat=True).distinct()
                objectives = Objective.objects.filter(id__in=objective_ids)
                task_ids = task_assignments.values_list('task_id', flat=True).distinct()
                tasks = Task.objects.filter(id__in=task_ids)
            else:
                objectives = Objective.objects.all()
                tasks = Task.objects.all()
                task_assignments = TaskAssignment.objects.all()

            if user_id:
                user = get_object_or_404(User, id=user_id)
                objective_ids = TaskAssignment.objects.filter(user=user) \
                    .values_list('task__objective_id', flat=True).distinct()
                objectives = objectives.filter(id__in=objective_ids)

            if objective_id:
                objectives = objectives.filter(id=objective_id)

            # Preload all task assignments for the listed objectives
            all_tasks = tasks.filter(objective__in=objectives)
            all_assignments = task_assignments.filter(task__in=all_tasks)

            # Preload all user profiles if requested
            profile_mapping = {}
            if show_profile:
                user_ids = all_assignments.values_list('user_id', flat=True).distinct()
                user_profiles = UserProfile.objects.filter(user__id__in=user_ids)
                profile_mapping = {
                    profile.user.id: UserProfileSerializer(profile).data
                    for profile in user_profiles
                }

            response_data = []
            for objective in objectives:
                # Collect all user IDs assigned to tasks of this objective
                tasks = [task for task in all_tasks if task.objective_id == objective.id]
                task_ids = [task.id for task in tasks]

                users_for_objective = all_assignments.filter(task_id__in=task_ids) \
                    .values_list('user_id', flat=True).distinct()

                if show_profile:
                    users_data = {
                        user_id: profile_mapping.get(user_id)
                        for user_id in users_for_objective
                    }
                else:
                    users_data = list(users_for_objective)

                response_data.append({
                    'id': objective.id,
                    'nombre': objective.nombre,
                    'descripcion': objective.descripcion,
                    'creation_user': objective.creation_user.id,
                    'creation_date': timezone.localtime(objective.creation_date),
                    'modification_user': objective.modification_user.id if objective.modification_user else None,
                    'modification_date': objective.modification_date if timezone.localtime(objective.modification_date)
                                         else None,
                    'tasks': task_ids,
                    'users': users_data
                })

            info_logger.info(
                f"Objectives listed successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            error_logger.error(
                f"Error listing objectives for user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ListObjectiveAndTaskView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    @extend_schema(
        summary="List objectives with tasks and user assignments",
        description=(
                "Returns objectives with their tasks and, for each task, a mapping of assigned users and assignment details.\n\n"
                "**Assignment data structure**:\n"
                "- Each task includes a `users` object mapping `user_id -> assignment info`.\n"
                "- Assignment info includes: `assignment_date`, `deliver_date`, `completion_date`, `rejection_reason`, and `objective_id`.\n\n"
                "**Access control**:\n"
                "- Non-staff users see only objectives where they have tasks assigned.\n"
                "- Staff users see all objectives.\n\n"
                "You may filter by `user_id` or `objective_id`."
        ),
        parameters=[
            OpenApiParameter(
                name='user_id',
                type=OpenApiTypes.INT,
                location='query',  # OpenApiParameter.QUERY to avoid warning
                description='(Staff only) Filter objectives where this user has tasks assigned.',
                required=False
            ),
            OpenApiParameter(
                name='objective_id',
                type=OpenApiTypes.INT,
                location='query',  # OpenApiParameter.QUERY to avoid warning
                description='Filter by a specific objective ID.',
                required=False
            ),
        ],
        responses={
            200: OpenApiResponse(
                description="List of objectives with nested tasks and assignment info per user.",
                response=inline_serializer(
                    name="ObjectiveWithTasksAndAssignments",
                    many=True,
                    fields={
                        "id": serializers.IntegerField(),
                        "nombre": serializers.CharField(),
                        "descripcion": serializers.CharField(allow_null=True, required=False),
                        "creation_user": serializers.IntegerField(),
                        "creation_date": serializers.DateTimeField(),
                        "modification_user": serializers.IntegerField(allow_null=True, required=False),
                        "modification_date": serializers.DateTimeField(allow_null=True, required=False),
                        "tasks": serializers.ListField(
                            child=inline_serializer(
                                name="TaskWithAssignments",
                                fields={
                                    "id": serializers.IntegerField(),
                                    "nombre": serializers.CharField(),
                                    "descripcion": serializers.CharField(allow_null=True, required=False),
                                    "fecha_inicio": serializers.DateTimeField(),
                                    "fecha_fin": serializers.DateTimeField(),
                                    "estado": serializers.IntegerField(),
                                    "users": serializers.DictField(
                                        child=inline_serializer(
                                            name="UserAssignmentDetail",
                                            fields={
                                                "assignment_date": serializers.DateTimeField(allow_null=True),
                                                "deliver_date": serializers.DateTimeField(allow_null=True),
                                                "completion_date": serializers.DateTimeField(allow_null=True),
                                                "rejection_reason": serializers.CharField(allow_null=True),
                                                "objective_id": serializers.IntegerField(allow_null=True),
                                            }
                                        )
                                    )
                                }
                            )
                        )
                    }
                ),
                examples=[
                    OpenApiExample(
                        name="OK - objectives with tasks and assignments",
                        summary="Each task contains a 'users' map (user_id → assignment details)",
                        value=[
                            {
                                "id": 2,
                                "nombre": "Objetivo Lectura",
                                "descripcion": "Lectura comprensiva de novelas",
                                "creation_user": 1,
                                "creation_date": "2025-05-10T09:00:00Z",
                                "modification_user": None,
                                "modification_date": None,
                                "tasks": [
                                    {
                                        "id": 18,
                                        "nombre": "Leer capítulo 1",
                                        "descripcion": "Comprensión del primer capítulo",
                                        "fecha_inicio": "2025-06-01T08:00:00Z",
                                        "fecha_fin": "2025-06-05T18:00:00Z",
                                        "estado": 1,
                                        "users": {
                                            "5": {
                                                "assignment_date": "2025-06-01T09:00:00Z",
                                                "deliver_date": "2025-06-04T12:00:00Z",
                                                "completion_date": "2025-06-04T11:59:00Z",
                                                "rejection_reason": None,
                                                "objective_id": 2
                                            },
                                            "6": {
                                                "assignment_date": "2025-06-01T10:00:00Z",
                                                "deliver_date": None,
                                                "completion_date": None,
                                                "rejection_reason": "Entregado fuera de plazo",
                                                "objective_id": 2
                                            }
                                        }
                                    }
                                ]
                            }
                        ],
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Bad request (invalid filters or internal error).",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Generic error",
                        value={"error": "An error occurred"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            )
        },
        operation_id="listObjectivesWithTasks"
    )
    def get(self, request):
        try:
            user = request.user
            user_id = request.query_params.get('user_id', None)
            objective_id = request.query_params.get('objective_id', None)

            if not user.is_staff:
                task_assignments = TaskAssignment.objects.filter(user=request.user)
                objective_ids = task_assignments.values_list('task__objective_id', flat=True).distinct()
                objectives = Objective.objects.filter(id__in=objective_ids)
                task_ids = task_assignments.values_list('task_id', flat=True).distinct()
                tasks = Task.objects.filter(id__in=task_ids)
                info_logger.info(
                    f"Normal user {user.id} requested its objectives",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Objective',
                        'view_name': self.__class__.__name__,
                    }
                )
            else:
                objectives = Objective.objects.all()
                tasks = Task.objects.all()
                task_assignments = TaskAssignment.objects.all()

            if user_id:
                user = get_object_or_404(User, id=user_id)
                objective_ids = TaskAssignment.objects.filter(user=user) \
                    .values_list('task__objective_id', flat=True).distinct()
                objectives = objectives.filter(id__in=objective_ids)

            if objective_id:
                objectives = objectives.filter(id=objective_id)

            response_data = []

            for objective in objectives:
                tasks2 = tasks.filter(objective=objective)

                # Fetch TaskAssignments for the tasks associated with the current objective
                task_assignments2 = task_assignments.filter(task__in=tasks2)
                task_assignments_mapping = {}

                for assignment in task_assignments2:
                    task_id = assignment.task.id
                    user_id = assignment.user.id
                    objective_id = assignment.objective.id if assignment.objective else None
                    assignment_date = assignment.assignment_date
                    deliver_date = assignment.deliver_date
                    completion_date = assignment.completion_date
                    rejection_reason = assignment.rejection_reason

                    if task_id not in task_assignments_mapping:
                        task_assignments_mapping[task_id] = []
                    task_assignments_mapping[task_id].append({
                        'user_id': user_id,
                        'assignment_date': assignment_date,
                        'deliver_date': deliver_date,
                        'completion_date': completion_date,
                        'rejection_reason': rejection_reason,
                        'objective_id': objective_id
                    })

                task_serializer = TaskSerializer(tasks2, many=True)

                # Modify the structure to include assignment information for each user
                for task in task_serializer.data:
                    task_id = task['id']
                    task['users'] = {}
                    if task_id in task_assignments_mapping:
                        for user_assignment in task_assignments_mapping[task_id]:
                            user_id = user_assignment['user_id']
                            task['users'][user_id] = {
                                'assignment_date': user_assignment['assignment_date'],
                                'deliver_date': user_assignment['deliver_date'],
                                'completion_date': user_assignment['completion_date'],
                                'rejection_reason': user_assignment['rejection_reason'],
                                'objective_id': user_assignment['objective_id']
                            }

                response_data.append({
                    'id': objective.id,
                    'nombre': objective.nombre,
                    'descripcion': objective.descripcion,
                    'creation_user': objective.creation_user.id,
                    'creation_date': timezone.localtime(objective.creation_date),
                    'modification_user': objective.modification_user.id if objective.modification_user else None,
                    'modification_date': objective.modification_date if timezone.localtime(objective.modification_date)
                                         else None,
                    'tasks': task_serializer.data
                })

            info_logger.info(
                f"Objectives and tasks listed successfully for user {user.id}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'Objective and Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            error_logger.error(
                f"Error retrieving objectives and tasks for user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'Objective and Task',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response(
                {'error': str(e)}, status=status.HTTP_400_BAD_REQUEST
            )


class CreateObjectiveView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    queryset = Objective.objects.all()
    serializer_class = ObjectiveSerializer

    @extend_schema(
        summary="Create a new objective",
        description=(
                "Creates a new objective. Only accessible to staff users.\n\n"
                "**Access control**:\n"
                "- Only users with staff privileges can create objectives. Non-staff users receive a 403 error.\n\n"
                "**Note**: Fields like `creation_user` and `creation_date` are automatically handled and not required in the request."
        ),
        request=inline_serializer(
            name="CreateObjectiveRequest",
            fields={
                "nombre": serializers.CharField(),
                "descripcion": serializers.CharField(allow_blank=True, required=False),
            }
        ),
        responses={
            201: OpenApiResponse(
                description="Objective created successfully.",
                response=inline_serializer(
                    name="CreateObjectiveResponse",
                    fields={
                        "id": serializers.IntegerField(),
                        "nombre": serializers.CharField(),
                        "descripcion": serializers.CharField(allow_null=True, required=False),
                        "creation_user": serializers.IntegerField(),
                        "creation_date": serializers.DateTimeField(),
                        "modification_user": serializers.IntegerField(allow_null=True, required=False),
                        "modification_date": serializers.DateTimeField(allow_null=True, required=False),
                    }
                ),
                examples=[
                    OpenApiExample(
                        name="Created objective",
                        summary="Successful creation of an objective",
                        value={
                            "id": 8,
                            "nombre": "Objetivo Historia",
                            "descripcion": "Estudio del siglo XX",
                            "creation_user": 1,
                            "creation_date": "2025-08-04T11:15:00Z",
                            "modification_user": None,
                            "modification_date": None
                        },
                        response_only=True,
                        status_codes=["201"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Invalid input or server error.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Validation error",
                        summary="Missing or invalid fields",
                        value={"nombre": ["This field is required."]},
                        response_only=True,
                        status_codes=["400"]
                    ),
                    OpenApiExample(
                        name="Server error",
                        summary="Unexpected server error",
                        value={"error": "Failed to create objective"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="Forbidden - only staff can create objectives.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Permission denied",
                        summary="Non-staff user tried to create an objective",
                        value={"error": "Only staff users can create objectives"},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            )
        },
        operation_id="createObjective"
    )
    def create(self, request, *args, **kwargs):
        if not request.user.is_staff:
            error_logger.error(
                f"Permission denied: User {request.user.id} tried to create an objective",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Only staff users can create objectives'}, status=status.HTTP_403_FORBIDDEN)

        try:
            response = super().create(request, *args, **kwargs)
            created_objective_id = response.data.get('id')
            info_logger.info(
                f"Objective with id {created_objective_id} created successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_id': created_objective_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error creating objective by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to create objective'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateObjectiveView(generics.UpdateAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    queryset = Objective.objects.all()
    serializer_class = ObjectiveSerializer

    @extend_schema(
        summary="Update an existing objective",
        description=(
                "Updates the fields of an existing objective. Only accessible to staff users.\n\n"
                "**Access control**:\n"
                "- Only users with staff privileges can update objectives. Non-staff users receive a 403 error.\n\n"
                "**Note**: Audit fields like `modification_user` and `modification_date` are handled automatically and are not needed in the request."
        ),
        request=inline_serializer(
            name="UpdateObjectiveRequest",
            fields={
                "nombre": serializers.CharField(required=False),
                "descripcion": serializers.CharField(allow_blank=True, required=False),
            }
        ),
        responses={
            200: OpenApiResponse(
                description="Objective updated successfully.",
                response=inline_serializer(
                    name="UpdateObjectiveResponse",
                    fields={
                        "id": serializers.IntegerField(),
                        "nombre": serializers.CharField(),
                        "descripcion": serializers.CharField(allow_null=True, required=False),
                        "creation_user": serializers.IntegerField(),
                        "creation_date": serializers.DateTimeField(),
                        "modification_user": serializers.IntegerField(allow_null=True, required=False),
                        "modification_date": serializers.DateTimeField(allow_null=True, required=False),
                    }
                ),
                examples=[
                    OpenApiExample(
                        name="Updated objective",
                        summary="Successful update of an objective",
                        value={
                            "id": 3,
                            "nombre": "Objetivo Historia Universal",
                            "descripcion": "Actualización del contenido",
                            "creation_user": 1,
                            "creation_date": "2025-07-15T10:00:00Z",
                            "modification_user": 1,
                            "modification_date": "2025-08-04T13:40:00Z"
                        },
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Invalid input or server error.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Validation error",
                        summary="Missing or invalid fields",
                        value={"nombre": ["This field may not be blank."]},
                        response_only=True,
                        status_codes=["400"]
                    ),
                    OpenApiExample(
                        name="Server error",
                        summary="Unexpected server error",
                        value={"error": "Failed to update objective"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="Forbidden - only staff can update objectives.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Permission denied",
                        summary="Non-staff user tried to update an objective",
                        value={"error": "Only staff users can update objectives"},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            )
        },
        operation_id="updateObjective"
    )
    def update(self, request, *args, **kwargs):
        objective_id = kwargs.get('pk')

        if not request.user.is_staff:
            error_logger.error(
                f"Permission denied: User {request.user.id} tried to update objective {objective_id}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': objective_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Only staff users can update objectives'}, status=status.HTTP_403_FORBIDDEN)

        try:
            response = super().update(request, *args, **kwargs)
            info_logger.info(
                f"Objective {objective_id} updated successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': objective_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error updating objective {objective_id} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': objective_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to update objective'}, status=status.HTTP_400_BAD_REQUEST)


class DeleteObjectiveView(generics.DestroyAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Objective.objects.all()
    serializer_class = ObjectiveSerializer

    @extend_schema(
        summary="Delete an objective",
        description=(
                "Deletes an existing objective identified by its primary key (ID).\n\n"
                "**Access control**:\n"
                "- Only staff users are allowed to delete objectives. Non-staff users receive a 403 Forbidden error.\n\n"
                "**Note**: This operation is irreversible."
        ),
        responses={
            204: OpenApiResponse(
                description="Objective deleted successfully.",
                examples=[
                    OpenApiExample(
                        name="Successful deletion",
                        summary="Objective deleted",
                        value=None,
                        response_only=True,
                        status_codes=["204"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Server error during deletion.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Server error",
                        summary="Unexpected error deleting objective",
                        value={"error": "Failed to delete objective"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="Forbidden - only staff can delete objectives.",
                response=OpenApiTypes.OBJECT,
                examples=[
                    OpenApiExample(
                        name="Permission denied",
                        summary="Non-staff user attempted deletion",
                        value={"error": "Only staff users can delete objectives"},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            )
        },
        operation_id="deleteObjective"
    )
    def destroy(self, request, *args, **kwargs):
        objective_id = kwargs.get('pk')

        if not request.user.is_staff:
            error_logger.error(
                f"Permission denied: User {request.user.id} tried to delete objective {objective_id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': objective_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Only staff users can delete objectives'}, status=status.HTTP_403_FORBIDDEN)

        try:
            response = super().destroy(request, *args, **kwargs)
            info_logger.info(
                f"Objective {objective_id} deleted successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': objective_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error deleting objective {objective_id} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': objective_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to delete objective'}, status=status.HTTP_400_BAD_REQUEST)


class AddTaskToObjectiveCView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    @extend_schema(
        summary="Add a task to an objective",
        description=(
                "Associates a task with an objective and optionally assigns the task to all users who already have tasks assigned "
                "from that objective. Also updates existing TaskAssignments to reflect the correct objective.\n\n"
                "**Access control:**\n"
                "- Only staff users or the creator of the objective can perform this operation.\n"
                "- If the requesting user is not authorized, a 403 Forbidden error is returned.\n\n"
                "**Automatic behavior:**\n"
                "- TaskAssignments for the task are updated to match the new objective.\n"
                "- If other users have tasks from the same objective assigned, this task is also assigned to them."
        ),
        request=OpenApiTypes.OBJECT,
        examples=[
            OpenApiExample(
                name="Assign task to objective",
                summary="Link task to objective and propagate assignments",
                value={
                    "task_id": 12,
                    "objective_id": 3,
                    "assignment_date": "2025-08-04"
                },
                request_only=True
            )
        ],
        responses={
            200: OpenApiResponse(
                description="Task successfully linked to objective and assigned to applicable users.",
                examples=[
                    OpenApiExample(
                        name="Success",
                        summary="Task added and assigned",
                        value={"message": "Task added to objective successfully"},
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Error during processing.",
                examples=[
                    OpenApiExample(
                        name="Server error",
                        summary="Something went wrong during the operation",
                        value={"error": "Failed to add task to objective"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="Unauthorized user tried to assign task to objective.",
                examples=[
                    OpenApiExample(
                        name="Permission denied",
                        summary="Non-creator/non-staff attempted assignment",
                        value={"error": "You do not have permission to add tasks to this objective."},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            )
        },
        operation_id="addTaskToObjective"
    )
    def post(self, request, *args, **kwargs):
        task_id = request.data.get('task_id')
        objective_id = request.data.get('objective_id')

        try:
            task = get_object_or_404(Task, pk=task_id)
            objective = get_object_or_404(Objective, pk=objective_id)

            if request.user != objective.creation_user and not request.user.is_staff:
                error_logger.error(
                    f"Permission denied: User {request.user.id} tried to add task {task_id} to objective {objective_id}",
                    extra={
                        'user': request.user,
                        'action': 'add',
                        'object_id': task_id,
                        'object_type': 'Task',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'You do not have permission to add tasks to this objective.'},
                                status=status.HTTP_403_FORBIDDEN)

            # Assign the objective to the task
            task.objective = objective
            task.save()

            # Update any existing TaskAssignment for this task to reflect the new objective
            updated_count = TaskAssignment.objects.filter(task=task).exclude(objective=objective).update(objective=objective)
            if updated_count > 0:
                info_logger.info(
                    f"Updated {updated_count} TaskAssignment(s) for task {task_id} with correct objective {objective_id}",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_id': task_id,
                        'object_type': 'TaskAssignment',
                        'related_object_id': objective_id,
                        'related_object_type': 'Objective',
                        'view_name': self.__class__.__name__,
                    }
                )

            # Assign this task to all users who have any task assigned from this objective (excluding users who already have this task assigned)
            assigned_user_ids = TaskAssignment.objects.filter(objective=objective) \
                .exclude(task=task) \
                .exclude(user__in=TaskAssignment.objects.filter(task=task).values('user')) \
                .values_list('user_id', flat=True) \
                .distinct()

            if assigned_user_ids:
                factory = APIRequestFactory()
                assign_task_view = AssignTaskView.as_view()
                auth_header = request.headers.get('Authorization')

                for user_id in assigned_user_ids:
                    task_request = factory.post(
                        '/assign-user/',
                        {
                            'task_id': task.id,
                            'user_id': user_id,
                            'assignment_date': request.data.get('assignment_date') or timezone.now().date(),
                        },
                        format='json'
                    )
                    task_request.user = request.user
                    if auth_header:
                        task_request.META['HTTP_AUTHORIZATION'] = auth_header

                    response = assign_task_view(task_request)

                    if response.status_code != 200:
                        response_data = response.data if isinstance(response, Response) else str(response)
                        error_logger.error(
                            f"Failed to assign task {task.id} to user {user_id} - Response: {response_data}",
                            extra={
                                'user': request.user,
                                'action': 'assign',
                                'object_id': task.id,
                                'object_type': 'Task',
                                'view_name': self.__class__.__name__,
                            }
                        )
                        return response  # Stop if one assignment fails

            info_logger.info(
                f"Task {task_id} successfully added to objective {objective_id} by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'add',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'related_object_id': objective_id,
                    'related_object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': 'Task added to objective successfully'}, status=status.HTTP_200_OK)

        except Exception as e:
            error_logger.error(
                f"Error adding task {task_id} to objective {objective_id} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'add',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'related_object_id': objective_id,
                    'related_object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to add task to objective'}, status=status.HTTP_400_BAD_REQUEST)



class RemoveTaskFromObjectiveCView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    @extend_schema(
        summary="Remove a task from an objective",
        description=(
                "Disassociates a task from its current objective and unassigns it from all users who had it assigned under that objective.\n\n"
                "**Access control:**\n"
                "- Only staff users or the creator of the objective can perform this operation.\n"
                "- If the task is not linked to any objective, a 400 error is returned.\n"
                "- If the user is not authorized, a 403 error is returned.\n\n"
                "**Automatic behavior:**\n"
                "- Any TaskAssignments for this task under the objective are removed.\n"
                "- The task itself is detached from the objective."
        ),
        request=OpenApiTypes.OBJECT,
        examples=[
            OpenApiExample(
                name="Remove task from objective",
                summary="Detach task from its objective and unassign from users",
                value={
                    "task_id": 17
                },
                request_only=True
            )
        ],
        responses={
            200: OpenApiResponse(
                description="Task successfully detached from objective and unassigned.",
                examples=[
                    OpenApiExample(
                        name="Success",
                        summary="Operation successful",
                        value={"message": "Task removed from objective and unassigned from users successfully"},
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Invalid request (e.g., task has no associated objective).",
                examples=[
                    OpenApiExample(
                        name="Not associated",
                        summary="Task had no objective to remove",
                        value={"error": "This task is not associated with any objective."},
                        response_only=True,
                        status_codes=["400"]
                    ),
                    OpenApiExample(
                        name="Failure",
                        summary="Unexpected error",
                        value={"error": "Failed to remove task from objective"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="Unauthorized user attempted the operation.",
                examples=[
                    OpenApiExample(
                        name="Permission denied",
                        summary="User not allowed to modify this objective",
                        value={"error": "You do not have permission to remove tasks from this objective."},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            )
        },
        operation_id="removeTaskFromObjective"
    )
    def post(self, request, *args, **kwargs):
        task_id = request.data.get('task_id')

        try:
            task = get_object_or_404(Task, pk=task_id)

            if not task.objective:
                error_logger.error(
                    f"Task {task_id} not associated with any objective - User: {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'remove',
                        'object_id': task_id,
                        'object_type': 'Task',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'This task is not associated with any objective.'},
                                status=status.HTTP_400_BAD_REQUEST)

            objective = task.objective

            if request.user != objective.creation_user and not request.user.is_staff:
                error_logger.error(
                    f"Permission denied: User {request.user.id} tried to remove task {task_id} from objective",
                    extra={
                        'user': request.user,
                        'action': 'remove',
                        'object_id': task_id,
                        'object_type': 'Task',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'You do not have permission to remove tasks from this objective.'},
                                status=status.HTTP_403_FORBIDDEN)

            # Unassign the task from all users assigned to it under this objective
            user_ids = TaskAssignment.objects.filter(task=task, objective=objective) \
                                             .values_list('user_id', flat=True) \
                                             .distinct()

            if user_ids:
                factory = APIRequestFactory()
                unassign_view = UnassignTaskView.as_view()
                auth_header = request.headers.get('Authorization')

                for user_id in user_ids:
                    unassign_request = factory.post(
                        '/unassign-task/',
                        {
                            'task_id': task.id,
                            'user_id': user_id,
                        },
                        format='json'
                    )
                    unassign_request.user = request.user
                    if auth_header:
                        unassign_request.META['HTTP_AUTHORIZATION'] = auth_header

                    response = unassign_view(unassign_request)

                    if response.status_code != 200:
                        response_data = response.data if isinstance(response, Response) else str(response)
                        error_logger.error(
                            f"Failed to unassign task {task.id} from user {user_id} - Response: {response_data}",
                            extra={
                                'user': request.user,
                                'action': 'unassign',
                                'object_id': task.id,
                                'object_type': 'Task',
                                'view_name': self.__class__.__name__,
                            }
                        )
                        return response  # Stop and return if any unassignment fails

            # Remove the objective from the task itself
            task.objective = None
            task.save()

            info_logger.info(
                f"Task {task_id} successfully removed from objective and unassigned from users by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'remove',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': 'Task removed from objective and unassigned from users successfully'},
                            status=status.HTTP_200_OK)

        except Exception as e:
            error_logger.error(
                f"Error removing task {task_id} from objective by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'remove',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to remove task from objective'},
                            status=status.HTTP_400_BAD_REQUEST)


class AssignObjectiveCView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Assign all tasks from an objective to a user",
        description=(
                "Assigns **all tasks associated with a specific objective** to a specified user.\n\n"
                "**Access control:**\n"
                "- Only users with staff privileges can invoke this operation.\n\n"
                "**Behavior:**\n"
                "- Each task in the objective is assigned individually using the AssignTaskView logic.\n"
                "- If any task assignment fails, the process stops and returns the error.\n\n"
                "**Requirements:**\n"
                "- `objective_id` must exist and contain tasks.\n"
                "- `user_id` must correspond to a valid user.\n\n"
                "**Assignment date:**\n"
                "- Uses `assignment_date` from the request if provided, otherwise defaults to today."
        ),
        request=OpenApiTypes.OBJECT,
        examples=[
            OpenApiExample(
                name="Assign objective tasks",
                summary="Assign all tasks of an objective to a user",
                value={
                    "objective_id": 3,
                    "user_id": 42,
                    "assignment_date": "2025-08-04"
                },
                request_only=True
            )
        ],
        responses={
            200: OpenApiResponse(
                description="All tasks from the objective were successfully assigned to the user.",
                examples=[
                    OpenApiExample(
                        name="Success",
                        summary="Tasks assigned",
                        value={"message": "All tasks assigned successfully"},
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Bad request due to missing or invalid parameters, or unexpected error.",
                examples=[
                    OpenApiExample(
                        name="Missing data",
                        summary="Objective has no tasks",
                        value={"error": "Missing data: Objective 3 doesn't have a tasks to assign"},
                        response_only=True,
                        status_codes=["400"]
                    ),
                    OpenApiExample(
                        name="Missing fields",
                        summary="Missing objective_id or user_id",
                        value={"error": "Objective ID and User ID are required"},
                        response_only=True,
                        status_codes=["400"]
                    ),
                    OpenApiExample(
                        name="Unexpected error",
                        summary="Unhandled internal error",
                        value={"error": "Unexpected error: [error details]"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="Permission denied for non-staff users.",
                examples=[
                    OpenApiExample(
                        name="Permission denied",
                        summary="Only staff can assign objective tasks",
                        value={"error": "Only staff users can assign tasks"},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            ),
            404: OpenApiResponse(
                description="User or objective does not exist.",
                examples=[
                    OpenApiExample(
                        name="Objective not found",
                        summary="Invalid objective_id",
                        value={"error": "Objective with ID 3 does not exist"},
                        response_only=True,
                        status_codes=["404"]
                    ),
                    OpenApiExample(
                        name="User not found",
                        summary="Invalid user_id",
                        value={"error": "User with ID 42 does not exist"},
                        response_only=True,
                        status_codes=["404"]
                    )
                ]
            )
        },
        operation_id="assignAllTasksFromObjective"
    )
    def post(self, request, *args, **kwargs):
        if not request.user.is_staff:
            error_logger.error(
                f"Permission denied: User {request.user.id} tried to assign tasks",
                extra={
                    'user': request.user,
                    'action': 'assign',
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Only staff users can assign tasks'}, status=status.HTTP_403_FORBIDDEN)

        objective_id = request.data.get('objective_id')
        user_id = request.data.get('user_id')

        if not objective_id or not user_id:
            error_logger.error(
                f"Missing parameters: User {request.user.id} did not provide objective_id or user_id",
                extra={
                    'user': request.user,
                    'action': 'assign',
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Objective ID and User ID are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            objective = Objective.objects.get(pk=objective_id)
            user = User.objects.get(pk=user_id)
            tasks = objective.tasks.all()

            if not tasks:
                error_message = f"Missing data: Objective {objective_id} doesn\'t have a tasks to assign"
                error_logger.error(
                    error_message,
                    extra={
                        'user': request.user,
                        'action': 'assign',
                        'object_type': 'Objective',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

            factory = APIRequestFactory()
            assign_task_view = AssignTaskView.as_view()

            auth_header = request.headers.get('Authorization')

            for task in tasks:
                task_request = factory.post(
                    '/assign-task/',
                    {
                        'task_id': task.id,
                        'user_id': user.id,
                        'objective_id': objective_id,
                        'assignment_date': request.data.get('assignment_date') or timezone.now().date(),
                    },
                    format='json'
                )
                task_request.user = request.user
                if auth_header:
                    task_request.META['HTTP_AUTHORIZATION'] = auth_header

                response = assign_task_view(task_request)

                if response.status_code != 200:
                    response_data = response.data if isinstance(response, Response) else str(response)
                    error_logger.error(
                        f"Failed to assign task {task.id} to user {user_id} - Response: {response_data}",
                        extra={
                            'user': request.user,
                            'action': 'assign',
                            'object_id': task.id,
                            'object_type': 'Task',
                            'view_name': self.__class__.__name__,
                        }
                    )
                    return response  # If one assignment fails, return the error immediately

            info_logger.info(
                f"All tasks from objective {objective_id} assigned to user {user_id} by staff {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'assign',
                    'object_id': objective_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': 'All tasks assigned successfully'}, status=status.HTTP_200_OK)

        except Objective.DoesNotExist:
            error_logger.error(
                f"Objective {objective_id} not found - Requested by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'assign',
                    'object_id': objective_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': f'Objective with ID {objective_id} does not exist'}, status=status.HTTP_404_NOT_FOUND)

        except User.DoesNotExist:
            error_logger.error(
                f"User {user_id} not found - Requested by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'assign',
                    'object_id': user_id,
                    'object_type': 'User',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': f'User with ID {user_id} does not exist'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            error_logger.error(
                f"Unexpected error while assigning tasks from objective {objective_id} to user {user_id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'assign',
                    'object_id': objective_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': f'Unexpected error: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)


class UnassignObjectiveCView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Unassign all tasks from an objective for a user",
        description=(
                "Removes all task assignments associated with a specific objective for a given user.\n\n"
                "**Access control:**\n"
                "- Only staff users are allowed to unassign objective tasks.\n\n"
                "**Behavior:**\n"
                "- Each task assignment related to the given user and objective is individually unassigned via the `UnassignTaskView`.\n"
                "- If any unassignment fails, the process stops and the error is returned immediately.\n\n"
                "**Requirements:**\n"
                "- `objective_id` and `user_id` must be provided.\n"
                "- The objective must exist and be linked to tasks assigned to the user."
        ),
        request=OpenApiTypes.OBJECT,
        examples=[
            OpenApiExample(
                name="Unassign objective tasks",
                summary="Unassign all tasks of an objective for a user",
                value={
                    "objective_id": 3,
                    "user_id": 42
                },
                request_only=True
            )
        ],
        responses={
            200: OpenApiResponse(
                description="All tasks were successfully unassigned for the specified user and objective.",
                examples=[
                    OpenApiExample(
                        name="Success",
                        summary="Tasks unassigned",
                        value={"message": "All tasks unassigned successfully"},
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Bad request due to missing fields or unexpected error.",
                examples=[
                    OpenApiExample(
                        name="Missing parameters",
                        summary="Missing objective_id or user_id",
                        value={"error": "Objective ID and User ID are required"},
                        response_only=True,
                        status_codes=["400"]
                    ),
                    OpenApiExample(
                        name="Unexpected error",
                        summary="Unhandled internal error",
                        value={"error": "Unexpected error: [error details]"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="Permission denied when user is not staff.",
                examples=[
                    OpenApiExample(
                        name="Permission denied",
                        summary="Non-staff users cannot unassign tasks",
                        value={"error": "Only staff users can unassign tasks"},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            ),
            404: OpenApiResponse(
                description="Objective or user not found, or no task assignments exist to unassign.",
                examples=[
                    OpenApiExample(
                        name="Objective not found",
                        summary="Invalid objective_id",
                        value={"error": "Objective with ID 3 does not exist"},
                        response_only=True,
                        status_codes=["404"]
                    ),
                    OpenApiExample(
                        name="User not found",
                        summary="Invalid user_id",
                        value={"error": "User with ID 42 does not exist"},
                        response_only=True,
                        status_codes=["404"]
                    ),
                    OpenApiExample(
                        name="No assignments",
                        summary="No tasks to unassign",
                        value={"error": "No tasks found to unassign for this user and objective"},
                        response_only=True,
                        status_codes=["404"]
                    )
                ]
            )
        },
        operation_id="unassignAllTasksFromObjective"
    )
    def post(self, request, *args, **kwargs):
        if not request.user.is_staff:
            error_logger.error(
                f"Permission denied: User {request.user.id} tried to unassign tasks",
                extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_type': 'TaskAssignment',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Only staff users can unassign tasks'}, status=status.HTTP_403_FORBIDDEN)

        objective_id = request.data.get('objective_id')
        user_id = request.data.get('user_id')

        if not objective_id or not user_id:
            error_logger.error(
                "Missing required fields: objective_id or user_id",
                extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_type': 'TaskAssignment',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Objective ID and User ID are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            objective = Objective.objects.get(pk=objective_id)
            user = User.objects.get(pk=user_id)
            task_assignments = TaskAssignment.objects.filter(task__objective=objective, user=user)

            if not task_assignments.exists():
                error_logger.error(
                    f"No tasks found to unassign for user {user_id} and objective {objective_id}",
                    extra={
                        'user': request.user,
                        'action': 'unassign',
                        'object_type': 'TaskAssignment',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'No tasks found to unassign for this user and objective'}, status=status.HTTP_404_NOT_FOUND)

            factory = APIRequestFactory()
            unassign_task_view = UnassignTaskView.as_view()
            auth_header = request.headers.get('Authorization')  # Get JWT token from original request

            for assignment in task_assignments:
                task_request = factory.post(
                    '/unassign-task/',
                    {
                        'task_id': assignment.task.id,
                        'user_id': user.id
                    },
                    format='json'
                )
                task_request.user = request.user  # Attach the authenticated user
                if auth_header:
                    task_request.META['HTTP_AUTHORIZATION'] = auth_header  # Set JWT token

                response = unassign_task_view(task_request)

                if response.status_code != 200:
                    response_data = response.data if isinstance(response, Response) else str(response)
                    error_logger.error(
                        f"Failed to unassign task {assignment.task.id} for user {user_id} - Response: {response_data}",
                        extra={
                            'user': request.user,
                            'action': 'unassign',
                            'object_id': assignment.task.id,
                            'object_type': 'TaskAssignment',
                            'view_name': self.__class__.__name__,
                        }
                    )
                    return response  # Stop and return error if one unassignment fails

            info_logger.info(
                f"All tasks unassigned successfully for user {user_id} and objective {objective_id}",
                extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_type': 'TaskAssignment',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': 'All tasks unassigned successfully'}, status=status.HTTP_200_OK)

        except Objective.DoesNotExist:
            error_logger.error(
                f"Objective {objective_id} does not exist",
                extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': f'Objective with ID {objective_id} does not exist'}, status=status.HTTP_404_NOT_FOUND)

        except User.DoesNotExist:
            error_logger.error(
                f"User {user_id} does not exist",
                extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_type': 'User',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': f'User with ID {user_id} does not exist'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            error_logger.error(
                f"Unexpected error while unassigning tasks for user {user_id} and objective {objective_id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_type': 'TaskAssignment',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': f'Unexpected error: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
