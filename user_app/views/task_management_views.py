import traceback
from datetime import date

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiExample, OpenApiResponse, OpenApiParameter, extend_schema
from rest_framework import generics
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication

from user_app.serializers import *
from user_app.utils import *

from django.db import transaction
from django.db.models import F
CLOSE_MARGIN = 3

class ListTasksView(ListAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        tasks = Task.objects.all().exclude(estado=Task.Estado.INACTIVO)

        if user.is_staff:
            return tasks

        return tasks.filter(
            Q(assignments__user=user) | Q(event__isnull=False)
        ).distinct()

    @extend_schema(
        summary="List tasks with filters, expansion and user profile enrichment",
        description=(
                "Returns tasks grouped by type (normal_tasks, punctual_tasks, events) with optional filters and expansions.\n\n"
                "**Behavior**:\n"
                "- If the requester is a non-staff user, results can be restricted to tasks assigned to them (depending on the view logic).\n"
                "- Staff users can typically list broader datasets.\n\n"
                "**Parameters**:\n"
                "- `user_id`: filter tasks assigned to a specific user.\n"
                "- `objective_id`: filter by objective.\n"
                "- `include_standalone`: if `true`, include tasks without objective.\n"
                "- `show_profile`: if `true`, each task's `users` map can include a user profile payload.\n"
                "- `expand_objective`: if `true`, `objective` is expanded as an object `{id, nombre}` instead of an ID.\n"
                "- `state`: one of `assigned`, `delivered`, `completed`, `rejected` (when supported by the view).\n"
                "- `overseer`: filter tasks assigned to users who list this overseer.\n\n"
                "**Notes**:\n"
                "- The exact shape of `users` may vary: it can be a map keyed by user_id with assignment details and (optionally) profile data.\n"
                "- No auditing fields are expected in the request for listings."
        ),
        parameters=[
            OpenApiParameter(
                name='user_id',
                type=OpenApiTypes.INT,
                location='query',  # OpenApiParameter.QUERY to avoid warning
                description='Filter tasks assigned to this user ID (optional)',
                required=False
            ),
            OpenApiParameter(
                name='objective_id',
                type=OpenApiTypes.INT,
                location='query',  # OpenApiParameter.QUERY to avoid warning
                description='Filter tasks by this objective ID (optional)',
                required=False
            ),
            OpenApiParameter(
                name='include_standalone',
                type=OpenApiTypes.BOOL,
                location='query',  # OpenApiParameter.QUERY to avoid warning
                description='If true, include standalone tasks without objective (default: false)',
                required=False
            ),
            OpenApiParameter(
                name='show_profile',
                type=OpenApiTypes.BOOL,
                location='query',  # OpenApiParameter.QUERY to avoid warning
                description='If true, include user profiles in the response (default: false)',
                required=False
            ),
            OpenApiParameter(
                name='expand_objective',
                type=OpenApiTypes.BOOL,
                location='query',  # OpenApiParameter.QUERY to avoid warning
                description='If true, expand objective field with its data (default: false)',
                required=False
            ),
            OpenApiParameter(
                name='state',
                type=OpenApiTypes.STR,
                location='query',  # OpenApiParameter.QUERY to avoid warning
                description='Filter by task assignment state (assigned, delivered, completed, rejected)',
                required=False
            ),
            OpenApiParameter(
                name='overseer',
                type=OpenApiTypes.INT,
                location='query',  # OpenApiParameter.QUERY to avoid warning
                description='Filter tasks assigned to users who have this overseer ID in their overseers list (optional)',
                required=False
            ),
        ],
        responses={
            200: OpenApiResponse(
                description='List of tasks (normal_tasks, punctual_tasks, events) with optional user assignments and profiles.',
                response=OpenApiTypes.OBJECT
            ),
            400: OpenApiResponse(
                description='Bad request (e.g., invalid user_id/objective_id, invalid state).',
                response=OpenApiTypes.OBJECT
            ),
        },
        examples=[
            OpenApiExample(
                'Successful Response',
                summary='Successful listing of tasks with assignments',
                value={
                    'normal_tasks': [
                        {
                            'id': 1,
                            'title': 'Task 1',
                            'objective': {'id': 3, 'nombre': 'Objective Name'},
                            'users': {
                                '2': {
                                    'assignment_date': '2025-05-30',
                                    'deliver_date': '2025-06-05',
                                    'completion_date': None,
                                    'rejection_reason': None,
                                    'objective_id': 3,
                                    'profile': {
                                        'id': 2,
                                        'nombre': 'Jhon',
                                        'apellidos': 'Doe',
                                        'dni_nie_pasaporte': '93517352L',
                                        'fecha_nacimiento': '2002-06-30',
                                        'profile_picture': None,
                                        'hogar': 0,
                                        'tipo': 0,
                                        'overseers': [],
                                    }
                                }
                            }
                        }
                    ],
                    'punctual_tasks': [],
                    'events': []
                },
                response_only=True,
                status_codes=['200']
            )
        ],
        operation_id="listTasksWithFilters"
    )
    def list(self, request, *args, **kwargs):
        try:
            queryset = self.filter_queryset(self.get_queryset())
            user_id = request.query_params.get('user_id', None)
            objective_id = request.query_params.get('objective_id', None)
            include_standalone = request.query_params.get('include_standalone', 'false').lower() == 'true'
            show_profile = request.query_params.get('show_profile', 'false').lower() == 'true'
            expand_objective = request.query_params.get('expand_objective', 'false').lower() == 'true'
            state = request.query_params.get('state', None)
            overseer_id = request.query_params.get('overseer_id', None)

            if state:
                state = sanitize_string(state.lower())
                if state not in STATE_CHOICES:
                    error_logger.error(
                        f"Invalid state filter: {state}",
                        extra={
                            'user': request.user,
                            'action': 'list',
                            'object_type': 'Task',
                            'view_name': self.__class__.__name__,
                        }
                    )
                    return Response(
                        {'error': f'Invalid state value. Valid values: {list(STATE_CHOICES.keys())}'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            if user_id is not None:
                queryset = queryset.filter(assignments__user__id=user_id)

            if objective_id is not None:
                if include_standalone:
                    queryset = queryset.filter(
                        Q(objective__id=objective_id) | Q(objective__isnull=True)
                    )
                else:
                    queryset = queryset.filter(objective__id=objective_id)

            user_ids_with_overseer = None
            # Filter by overseer_id
            if overseer_id is not None:
                try:
                    overseer_id = int(overseer_id)
                except ValueError as e:
                    error_logger.error(
                        f"Invalid overseer ID: {str(e)}",
                        extra={
                            'user': request.user,
                            'action': 'list',
                            'object_type': 'Task',
                            'view_name': self.__class__.__name__,
                            'stack_trace': traceback.format_exc(),
                        }
                    )
                    return Response(
                        {'error': 'overseer must be an integer'}, status=status.HTTP_400_BAD_REQUEST
                    )

                user_profiles_with_overseer = UserProfile.objects.filter(overseers__id=overseer_id)
                user_ids_with_overseer = user_profiles_with_overseer.values_list('user_id', flat=True)
                queryset = queryset.filter(assignments__user__id__in=user_ids_with_overseer)

            if expand_objective:
                objective_ids = queryset.values_list('objective', flat=True).distinct()
                objectives = Objective.objects.filter(id__in=objective_ids)
                objective_map = {obj.id: {"id": obj.id, "nombre": obj.nombre} for obj in objectives}
            else:
                objective_map = {}

            # Fetch all TaskAssignments for the tasks in the queryset
            task_assignments = TaskAssignment.objects.filter(task__in=queryset)

            if not request.user.is_staff:
                task_assignments = task_assignments.filter(user_id=request.user.id)

            # Filter assignments by state
            if state:
                if state == 'assigned':
                    task_assignments = task_assignments.filter(
                        deliver_date__isnull=True, completion_date__isnull=True, rejection_reason__isnull=True
                    )
                elif state == 'delivered':
                    task_assignments = task_assignments.filter(
                        deliver_date__isnull=False, completion_date__isnull=True, rejection_reason__isnull=True
                    )
                elif state == 'completed':
                    task_assignments = task_assignments.filter(
                        completion_date__isnull=False, rejection_reason__isnull=True
                    )
                elif state == 'rejected':
                    task_assignments = task_assignments.filter(
                        rejection_reason__isnull=False
                    )

                # Narrow queryset to tasks with matching assignments
                task_ids = task_assignments.values_list('task__id', flat=True).distinct()
                queryset = queryset.filter(id__in=task_ids)

            if overseer_id is not None and user_ids_with_overseer is not None:
                task_assignments = task_assignments.filter(user__id__in=user_ids_with_overseer)

            if show_profile:
                user_ids = set(a.user.id for a in task_assignments)
                user_profiles = UserProfile.objects.filter(user__id__in=user_ids)
                user_profile_map = {profile.user.id: UserProfileSerializer(profile).data for profile in user_profiles}
            else:
                user_profile_map = {}

            # Fetch all TaskAssignments for the tasks in the queryset
            # task_assignments = TaskAssignment.objects.filter(task__in=queryset)
            task_assignments_mapping = {}
            for assignment in task_assignments:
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

            normal_tasks = NormalTask.objects.filter(id__in=queryset)
            punctual_tasks = PunctualTask.objects.filter(id__in=queryset)
            events = Event.objects.filter(id__in=queryset)

            normal_task_serializer = NormalTaskSerializer(normal_tasks, many=True)
            punctual_task_serializer = PunctualTaskSerializer(punctual_tasks, many=True)
            event_serializer = EventSerializer(events, many=True)

            # Modify the structure to include assignment information for each user
            for serializer in (normal_task_serializer, punctual_task_serializer, event_serializer):
                for task in serializer.data:
                    task_id = task['id']
                    if expand_objective and task.get('objective'):
                        obj_id = task['objective']
                        task['objective'] = objective_map.get(obj_id, None)

                    task['users'] = {}
                    if task_id in task_assignments_mapping:
                        for user_assignment in task_assignments_mapping[task_id]:
                            user_id = user_assignment['user_id']
                            task['users'][user_id] = {
                                'assignment_date': user_assignment['assignment_date'],
                                'deliver_date': user_assignment['deliver_date'],
                                'completion_date': user_assignment['completion_date'],
                                'rejection_reason': user_assignment['rejection_reason'],
                                'objective_id': user_assignment['objective_id'],
                                'profile': user_profile_map.get(user_id, None)
                            }

            response_data = {
                'normal_tasks': normal_task_serializer.data,
                'punctual_tasks': punctual_task_serializer.data,
                'events': event_serializer.data,
            }

            # Log successful task listing
            info_logger.info(
                f"Tasks listed successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(response_data, status=status.HTTP_200_OK)

        except TypeError as e:
            error_message = f"user_id value is not filled"
            error_logger.error(
                f"Error listing tasks: {str(error_message)}. Inner error: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),  # Include stack trace for debugging
                }
            )
            return Response(
                {'error': str(error_message)}, status=status.HTTP_400_BAD_REQUEST
            )
        except ValueError as e:
            error_message = f"user_id is not an interger"
            error_logger.error(
                f"Error listing tasks: {str(error_message)}. Inner error: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),  # Include stack trace for debugging
                }
            )
            return Response(
                {'error': str(error_message)}, status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            error_logger.error(
                f"Error listing tasks: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),  # Include stack trace for debugging
                }
            )
            return Response(
                {'error': str(e)}, status=status.HTTP_400_BAD_REQUEST
            )


class CreateNormalTaskView(generics.CreateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = NormalTask.objects.all()
    serializer_class = NormalTaskSerializer

    @extend_schema(
        request=NormalTaskSerializer,
        responses={
            201: NormalTaskSerializer,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Successful creation",
                summary="Example of a successfully created normal task",
                value={
                    "id": 10,
                    "cabecera": "Daily Standup",
                    "cuerpo": "Short daily sync with the team",
                    "puntos": 3,
                    "estado": 1,  # ACTIVO
                    "objective": 7,
                    "periodicidad": 0  # DIARIA
                },
                response_only=True
            ),
            OpenApiExample(
                name="Only staff can create",
                summary="Attempt by non-staff user",
                value={"error": "Only staff users can create tasks"},
                status_codes=["403"],
                response_only=True
            ),
            OpenApiExample(
                name="Validation error",
                summary="Missing required field",
                value={"error": "cabecera is required"},
                status_codes=["400"],
                response_only=True
            )
        ]
    )
    def create(self, request, *args, **kwargs):
        try:
            if not request.user.is_staff:
                info_logger.info(
                    f"Unauthorized normal task creation attempt by user {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'create',
                        'object_type': 'NormalTask',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff users can create tasks'}, status=status.HTTP_403_FORBIDDEN)

            response = super().create(request, *args, **kwargs)
            task_id = response.data.get('id', None)
            # Log successful task creation, including the task ID
            info_logger.info(
                f"Normal task created successfully by user {request.user.id}, Task ID: {task_id}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'NormalTask',
                    'object_id': task_id,  # Include the task ID in the log
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            # Log error if something goes wrong
            error_logger.error(
                f"Error creating normal task: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'NormalTask',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),  # Include stack trace for debugging
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class CreatePunctualTaskView(generics.CreateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = PunctualTask.objects.all()
    serializer_class = PunctualTaskSerializer

    @extend_schema(
        request=PunctualTaskSerializer,
        responses={
            201: PunctualTaskSerializer,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT
        },
        examples=[
            OpenApiExample(
                name="Successful creation",
                summary="Example of a successfully created punctual task",
                value={
                    "id": 12,
                    "cabecera": "Reunión con el cliente",
                    "cuerpo": "Presentar avances del sprint",
                    "puntos": 4,
                    "estado": 1,
                    "objective": 3,
                    "fecha_inicio": "2025-08-01",
                    "fecha_fin": "2025-08-01",
                    "ubicacion": "Sala 2B"
                },
                response_only=True
            ),
            OpenApiExample(
                name="Only staff can create",
                summary="Attempt by non-staff user",
                value={"error": "Only staff users can create tasks"},
                status_codes=["403"],
                response_only=True
            ),
            OpenApiExample(
                name="Validation error",
                summary="Missing required field",
                value={"error": "fecha_inicio is required"},
                status_codes=["400"],
                response_only=True
            )
        ]
    )
    def create(self, request, *args, **kwargs):
        try:
            if not request.user.is_staff:
                info_logger.info(
                    f"Unauthorized punctual task creation attempt by user {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'create',
                        'object_type': 'PunctualTask',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff users can create tasks'}, status=status.HTTP_403_FORBIDDEN)

            response = super().create(request, *args, **kwargs)
            task_id = response.data.get('id', None)
            info_logger.info(
                f"Punctual task created successfully by user {request.user.id}, Task ID: {task_id}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'PunctualTask',
                    'object_id': task_id,  # Include task ID in the log
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error creating punctual task: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'PunctualTask',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class CreateEventView(generics.CreateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    @extend_schema(
        request=EventSerializer,
        responses={
            201: EventSerializer,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT
        },
        examples=[
            OpenApiExample(
                'Successful creation',
                summary='Example of a successfully created event',
                value={
                    'id': 12,
                    'cabecera': 'Hackathon 2025',
                    'cuerpo': 'University-wide coding event',
                    'puntos': 8,
                    'estado': 1,
                    'objective': 3,
                    'fecha_inicio': '2025-09-15',
                    'fecha_fin': '2025-09-16',
                    'limite_integrantes': 20,
                    'ubicacion': 'Campus Auditorium'
                },
                response_only=True
            ),
            OpenApiExample(
                'Missing required fields',
                summary='Error when required fields are missing',
                value={
                    'fecha_inicio': ['This field is required.'],
                    'fecha_fin': ['This field is required.']
                },
                response_only=True,
                status_codes=["400"]
            ),
            OpenApiExample(
                'Not staff user',
                summary='Error when non-staff user tries to create event',
                value={
                    'error': 'Only staff users can create tasks'
                },
                response_only=True,
                status_codes=["403"]
            ),
        ]
    )
    def create(self, request, *args, **kwargs):
        try:
            if not request.user.is_staff:
                info_logger.info(
                    f"Unauthorized event creation attempt by user {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'create',
                        'object_type': 'Event',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff users can create tasks'}, status=status.HTTP_403_FORBIDDEN)

            response = super().create(request, *args, **kwargs)
            event_id = response.data.get('id', None)
            info_logger.info(
                f"Event created successfully by user {request.user.id}, Event ID: {event_id}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'Event',
                    'object_id': event_id,  # Include event ID in the log
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error creating event: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'Event',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class UpdateNormalTaskView(generics.UpdateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = NormalTask.objects.all()
    serializer_class = NormalTaskSerializer

    @extend_schema(
        request=NormalTaskSerializer,
        responses={
            200: NormalTaskSerializer,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Successful update",
                summary="Example of a successfully updated normal task",
                value={
                    "id": 10,
                    "cabecera": "Updated Standup",
                    "cuerpo": "Updated description",
                    "puntos": 4,
                    "estado": 1,
                    "objective": 7,
                    "periodicidad": 1  # SEMANAL
                },
                response_only=True
            ),
            OpenApiExample(
                name="Forbidden",
                summary="Attempt to update by a non-staff user",
                value={"error": "Only staff users can update tasks"},
                status_codes=["403"],
                response_only=True
            ),
            OpenApiExample(
                name="Validation error",
                summary="Missing required field",
                value={"error": "cabecera is required"},
                status_codes=["400"],
                response_only=True
            )
        ]
    )
    def update(self, request, *args, **kwargs):
        try:
            if not request.user.is_staff:
                info_logger.info(
                    f"Unauthorized normal task update attempt by user {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_type': 'NormalTask',
                        'object_id': kwargs['pk'],
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff users can update tasks'}, status=status.HTTP_403_FORBIDDEN)

            response = super().update(request, *args, **kwargs)
            info_logger.info(
                f"Normal task with id {kwargs['pk']} updated by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_type': 'NormalTask',
                    'object_id': kwargs['pk'],  # Include task ID in the log
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error updating normal task with id {kwargs['pk']}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_type': 'NormalTask',
                    'object_id': kwargs['pk'],
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class UpdatePunctualTaskView(generics.UpdateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = PunctualTask.objects.all()
    serializer_class = PunctualTaskSerializer

    @extend_schema(
        request=PunctualTaskSerializer,
        responses={
            200: PunctualTaskSerializer,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Successful update",
                summary="Example of a successfully updated punctual task",
                value={
                    "id": 21,
                    "cabecera": "Team Meeting",
                    "cuerpo": "Monthly planning session",
                    "puntos": 5,
                    "estado": 1,  # ACTIVO
                    "objective": 3,
                    "fecha": "2025-08-20T14:00:00Z"
                },
                response_only=True
            ),
            OpenApiExample(
                name="Forbidden",
                summary="Attempt to update by a non-staff user",
                value={"error": "Only staff users can update tasks"},
                status_codes=["403"],
                response_only=True
            ),
            OpenApiExample(
                name="Validation error",
                summary="Missing required field or invalid data",
                value={"error": "fecha is required"},
                status_codes=["400"],
                response_only=True
            )
        ]
    )
    def update(self, request, *args, **kwargs):
        try:
            if not request.user.is_staff:
                info_logger.info(
                    f"Unauthorized punctual task update attempt by user {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_type': 'PunctualTask',
                        'object_id': kwargs['pk'],  # Include task ID in log
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff users can update tasks'}, status=status.HTTP_403_FORBIDDEN)

            response = super().update(request, *args, **kwargs)
            info_logger.info(
                f"Punctual task with id {kwargs['pk']} updated by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_type': 'PunctualTask',
                    'object_id': kwargs['pk'],  # Include task ID in log
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error updating punctual task with id {kwargs['pk']}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_type': 'PunctualTask',
                    'object_id': kwargs['pk'],  # Include task ID in error log
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class UpdateEventView(generics.UpdateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    @extend_schema(
        request=EventSerializer,
        responses={
            200: EventSerializer,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Successful update",
                summary="Example of a successfully updated event",
                value={
                    "id": 13,
                    "cabecera": "Client Demo",
                    "cuerpo": "Demonstration for the client stakeholders",
                    "puntos": 4,
                    "estado": 1,  # ACTIVO
                    "objective": 6,
                    "fecha_inicio": "2025-08-15T10:00:00Z",
                    "fecha_fin": "2025-08-15T11:00:00Z"
                },
                response_only=True
            ),
            OpenApiExample(
                name="Forbidden",
                summary="Attempt to update an event by a non-staff user",
                value={"error": "Only staff users can update tasks"},
                status_codes=["403"],
                response_only=True
            ),
            OpenApiExample(
                name="Validation error",
                summary="Missing or invalid field during event update",
                value={"error": "fecha_inicio must be earlier than fecha_fin"},
                status_codes=["400"],
                response_only=True
            )
        ]
    )
    def update(self, request, *args, **kwargs):
        try:
            if not request.user.is_staff:
                info_logger.info(
                    f"Unauthorized event update attempt by user {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_type': 'Event',
                        'object_id': kwargs['pk'],  # Log the event ID
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff users can update tasks'}, status=status.HTTP_403_FORBIDDEN)

            response = super().update(request, *args, **kwargs)
            info_logger.info(
                f"Event with id {kwargs['pk']} updated by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_type': 'Event',
                    'object_id': kwargs['pk'],  # Log the event ID
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error updating event with id {kwargs['pk']}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_type': 'Event',
                    'object_id': kwargs['pk'],
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class DeleteNormalTaskView(generics.DestroyAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = NormalTask.objects.all()

    @extend_schema(
        responses={
            204: None,
            403: OpenApiTypes.OBJECT,
            400: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Successful deletion",
                summary="Task deleted successfully (no content)",
                value=None,
                status_codes=["204"],
                response_only=True
            ),
            OpenApiExample(
                name="Forbidden",
                summary="Attempt to delete a task by a non-staff user",
                value={"error": "Only staff users can delete tasks"},
                status_codes=["403"],
                response_only=True
            ),
            OpenApiExample(
                name="Deletion error",
                summary="Server-side error while deleting a task",
                value={"error": "Something went wrong"},
                status_codes=["400"],
                response_only=True
            )
        ]
    )
    def destroy(self, request, *args, **kwargs):
        try:
            if not request.user.is_staff:
                info_logger.info(
                    f"Unauthorized task deletion attempt by user {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'delete',
                        'object_type': 'NormalTask',
                        'object_id': kwargs['pk'],
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff users can delete tasks'}, status=status.HTTP_403_FORBIDDEN)

            response = super().destroy(request, *args, **kwargs)
            info_logger.info(
                f"Normal task with id {kwargs['pk']} deleted by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_type': 'NormalTask',
                    'object_id': kwargs['pk'],
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error deleting normal task with id {kwargs['pk']}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_type': 'NormalTask',
                    'object_id': kwargs['pk'],
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class DeletePunctualTaskView(generics.DestroyAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = PunctualTask.objects.all()

    @extend_schema(
        responses={
            204: None,
            403: OpenApiTypes.OBJECT,
            400: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Successful deletion",
                summary="Task deleted successfully (no content)",
                value=None,
                status_codes=["204"],
                response_only=True
            ),
            OpenApiExample(
                name="Forbidden",
                summary="Attempt to delete a punctual task by a non-staff user",
                value={"error": "Only staff users can delete tasks"},
                status_codes=["403"],
                response_only=True
            ),
            OpenApiExample(
                name="Deletion error",
                summary="Server-side error while deleting a punctual task",
                value={"error": "Something went wrong"},
                status_codes=["400"],
                response_only=True
            )
        ]
    )
    def destroy(self, request, *args, **kwargs):
        try:
            if not request.user.is_staff:
                info_logger.info(
                    f"Unauthorized task deletion attempt by user {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'delete',
                        'object_type': 'PunctualTask',
                        'object_id': kwargs['pk'],
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff users can delete tasks'}, status=status.HTTP_403_FORBIDDEN)

            response = super().destroy(request, *args, **kwargs)
            info_logger.info(
                f"Punctual task with id {kwargs['pk']} deleted by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_type': 'PunctualTask',
                    'object_id': kwargs['pk'],
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error deleting punctual task with id {kwargs['pk']}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_type': 'PunctualTask',
                    'object_id': kwargs['pk'],
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class DeleteEventView(generics.DestroyAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Event.objects.all()

    @extend_schema(
        responses={
            204: None,
            403: OpenApiTypes.OBJECT,
            400: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Successful deletion",
                summary="Event deleted successfully (no content)",
                value=None,
                status_codes=["204"],
                response_only=True
            ),
            OpenApiExample(
                name="Forbidden",
                summary="Attempt to delete an event by a non-staff user",
                value={"error": "Only staff users can delete tasks"},
                status_codes=["403"],
                response_only=True
            ),
            OpenApiExample(
                name="Deletion error",
                summary="Server-side error while deleting an event",
                value={"error": "Something went wrong"},
                status_codes=["400"],
                response_only=True
            )
        ]
    )
    def destroy(self, request, *args, **kwargs):
        try:
            if not request.user.is_staff:
                info_logger.info(
                    f"Unauthorized event deletion attempt by user {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'delete',
                        'object_type': 'Event',
                        'object_id': kwargs['pk'],
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff users can delete tasks'}, status=status.HTTP_403_FORBIDDEN)

            response = super().destroy(request, *args, **kwargs)
            info_logger.info(
                f"Event with id {kwargs['pk']} deleted by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_type': 'Event',
                    'object_id': kwargs['pk'],
                    'view_name': self.__class__.__name__,
                }
            )
            return response
        except Exception as e:
            error_logger.error(
                f"Error deleting event with id {kwargs['pk']}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_type': 'Event',
                    'object_id': kwargs['pk'],
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class AssignTaskView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer"},
                    "user_id": {"type": "integer"},
                    "assignment_date": {
                        "type": "string",
                        "format": "date",
                        "nullable": True
                    }
                },
                "required": ["task_id", "user_id"]
            }
        },
        responses={
            200: OpenApiTypes.OBJECT,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
            500: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Assign task to another user (staff only)",
                request_only=True,
                value={
                    "task_id": 12,
                    "user_id": 5,
                    "assignment_date": "2025-07-29"
                },
            ),
            OpenApiExample(
                name="Join an event (non-staff user self-assign)",
                request_only=True,
                value={
                    "task_id": 7,
                    "user_id": 3
                }
            ),
            OpenApiExample(
                name="Successful assignment response",
                response_only=True,
                value={"message": "Task assigned successfully"}
            ),
            OpenApiExample(
                name="Error: Task already assigned",
                response_only=True,
                value={"error": "Task already assigned to this user"}
            ),
            OpenApiExample(
                name="Error: Event is full",
                response_only=True,
                value={"error": "Event is full"}
            ),
            OpenApiExample(
                name="Error: Only staff users can assign tasks",
                response_only=True,
                value={"error": "Only staff users can assign tasks"}
            ),
            OpenApiExample(
                name="Error: Non-staff can only join events",
                response_only=True,
                value={"error": "Non-staff users can only join events"}
            ),
            OpenApiExample(
                name="Error: Task not found",
                response_only=True,
                value={"error": "Task not found"}
            ),
            OpenApiExample(
                name="Error: Unexpected server error",
                response_only=True,
                value={"error": "Error assigning task"}
            ),
        ],
        operation_id="assignTask",
        description=(
            "Assign a task to a user.\n\n"
            "- Staff users can assign any task to any user.\n"
            "- Non-staff users can only assign themselves to events.\n"
            "- Event capacity is enforced.\n"
            "- Duplicate assignments are prevented."
        )
    )
    def post(self, request, *args, **kwargs):

        task_id = request.data.get("task_id")
        user_id = request.data.get("user_id")

        try:
            # ---------- BASIC VALIDATION ----------
            if not task_id or not user_id:
                error_message = "Task ID and User ID are required"
                error_logger.error(error_message, extra={
                    "user": request.user,
                    "action": "assign",
                    "object_id": task_id,
                    "object_type": "Task",
                    "view_name": self.__class__.__name__,
                })
                return Response({"error": error_message}, status=status.HTTP_400_BAD_REQUEST)

            task = Task.objects.get(pk=task_id)
            user = User.objects.get(pk=user_id)

            assignment_date = request.data.get("assignment_date") or date.today()
            objective = task.objective if task.objective else None

            # ---------- EVENT DETECTION ----------
            try:
                event_task = task.event
            except Event.DoesNotExist:
                event_task = None

            is_event = event_task is not None

            # ---------- PERMISSION CHECK ----------
            if not is_event and not request.user.is_staff:
                error_message = "Only staff users can assign tasks"
                error_logger.error(error_message, extra={
                    "user": request.user,
                    "action": "assign",
                    "object_id": task_id,
                    "object_type": "Task",
                    "view_name": self.__class__.__name__,
                })
                return Response({"error": error_message}, status=status.HTTP_403_FORBIDDEN)

            if is_event and not (request.user == user or request.user.is_staff):
                error_message = "Only staff users can assign tasks"
                error_logger.error(error_message, extra={
                    "user": request.user,
                    "action": "assign",
                    "object_id": task_id,
                    "object_type": "Task",
                    "view_name": self.__class__.__name__,
                })
                return Response({"error": error_message}, status=status.HTTP_403_FORBIDDEN)

            # ---------- TRANSACTION BLOCK ----------
            with transaction.atomic():

                # ---------- DUPLICATE CHECK (FIRST AUTHORITY) ----------
                if TaskAssignment.objects.filter(task=task, user=user).exists():

                    if request.user == user:
                        error_message = "You have already joined this event"
                        action_type = "join"
                        object_type = "Event"
                    else:
                        error_message = "Task already assigned to this user"
                        action_type = "assign"
                        object_type = "Task"

                    error_logger.error(error_message, extra={
                        "user": request.user,
                        "action": action_type,
                        "object_id": task_id,
                        "object_type": object_type,
                        "view_name": self.__class__.__name__,
                    })

                    return Response({"error": error_message}, status=status.HTTP_400_BAD_REQUEST)

                # ---------- EVENT CAPACITY + LOCK ----------
                if is_event:
                    event_locked = Event.objects.select_for_update().get(pk=task.pk)

                    close_threshold = max(
                        0,
                        event_locked.limite_integrantes - CLOSE_MARGIN
                    )

                    if event_locked.numero_integrantes >= close_threshold:
                        real_count = TaskAssignment.objects.filter(task=task).count()
                        if real_count != event_locked.numero_integrantes:
                            event_locked.numero_integrantes = real_count
                            event_locked.save(update_fields=["numero_integrantes"])

                    if event_locked.numero_integrantes >= event_locked.limite_integrantes:
                        error_message = "Event is full"
                        error_logger.error(error_message, extra={
                            "user": request.user,
                            "action": "assign",
                            "object_id": task_id,
                            "object_type": "Event",
                            "view_name": self.__class__.__name__,
                        })
                        return Response({"error": error_message}, status=status.HTTP_400_BAD_REQUEST)

                # ---------- CREATE ASSIGNMENT ----------
                TaskAssignment.objects.create(
                    task=task,
                    user=user,
                    objective=objective,
                    assignment_date=assignment_date
                )

                # ---------- UPDATE EVENT COUNTER ----------
                if is_event:
                    Event.objects.filter(pk=task.pk).update(
                        numero_integrantes=F("numero_integrantes") + 1
                    )

                # ---------- SUCCESS LOG ----------
                if request.user == user:
                    success_message = "You have successfully joined the event"
                    log_action = "join"
                    object_type = "Event"
                else:
                    success_message = "Task assigned successfully"
                    log_action = "assign"
                    object_type = "Task"

                info_logger.info(
                    f"Task {task_id} processed successfully by user {request.user.id}",
                    extra={
                        "user": request.user,
                        "action": log_action,
                        "object_id": task_id,
                        "object_type": object_type,
                        "view_name": self.__class__.__name__,
                    }
                )

                return Response({"message": success_message}, status=status.HTTP_200_OK)

        # ---------- EXCEPTIONS ----------
        except Task.DoesNotExist:
            error_message = f"Task with ID {task_id} does not exist"
            error_logger.error(error_message, extra={
                "user": request.user,
                "action": "assign",
                "object_id": task_id,
                "object_type": "Task",
                "view_name": self.__class__.__name__,
            })
            return Response({"error": error_message}, status=status.HTTP_404_NOT_FOUND)

        except User.DoesNotExist:
            error_message = f"User with ID {user_id} does not exist"
            error_logger.error(error_message, extra={
                "user": request.user,
                "action": "assign",
                "object_id": task_id,
                "object_type": "Task",
                "view_name": self.__class__.__name__,
            })
            return Response({"error": error_message}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            error_message = f"Unexpected error assigning task: {str(e)}"
            error_logger.error(error_message, extra={
                "user": request.user,
                "action": "assign",
                "object_id": task_id,
                "object_type": "Task",
                "view_name": self.__class__.__name__,
            })
            return Response({"error": error_message}, status=status.HTTP_400_BAD_REQUEST)


class UnassignTaskView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer"},
                    "user_id": {"type": "integer"},
                },
                "required": ["task_id", "user_id"]
            }
        },
        responses={
            200: OpenApiTypes.OBJECT,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Unassign task (staff only)",
                request_only=True,
                value={
                    "task_id": 12,
                    "user_id": 5
                },
            ),
            OpenApiExample(
                name="Leave event (non-staff self-unassign)",
                request_only=True,
                value={
                    "task_id": 7,
                    "user_id": 3
                },
            ),
            OpenApiExample(
                name="Successful unassignment response",
                response_only=True,
                value={"message": "Task unassigned successfully"},
            ),
            OpenApiExample(
                name="Successful event leave response",
                response_only=True,
                value={"message": "You have successfully left the event"},
            ),
            OpenApiExample(
                name="Error: Only staff users can unassign tasks",
                response_only=True,
                value={"error": "Only staff users can unassign tasks"},
            ),
            OpenApiExample(
                name="Error: Task or user does not exist",
                response_only=True,
                value={"error": "Task with ID 999 does not exist"},
            ),
        ],
        operation_id="unassignTask",
        description=(
                "Unassign a task from a user. Staff users can unassign any user from any task. "
                "Non-staff users can only unassign themselves from events."
        ),
    )
    def post(self, request, *args, **kwargs):

        task_id = request.data.get('task_id')
        user_id = request.data.get('user_id')

        try:

            if not task_id or not user_id:
                error_message = 'Task ID and User ID are required'
                error_logger.error(error_message, extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                })
                return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

            task = Task.objects.get(id=task_id)
            user = User.objects.get(id=user_id)

            # ---------- EVENT DETECTION ----------
            try:
                event_task = task.event
            except Event.DoesNotExist:
                event_task = None

            with transaction.atomic():

                # ---------- PERMISSION LOGIC ----------
                if event_task and request.user == user:
                    # Non-staff can only self-unassign from events
                    if not request.user.is_staff:
                        pass  # allowed
                else:
                    if not request.user.is_staff:
                        error_message = 'Only staff users can unassign tasks'
                        error_logger.error(error_message, extra={
                            'user': request.user,
                            'action': 'unassign',
                            'object_id': task_id,
                            'object_type': 'Task',
                            'view_name': self.__class__.__name__,
                        })
                        return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

                # ---------- ENSURE ASSIGNMENT EXISTS ----------
                try:
                    assignment = TaskAssignment.objects.select_for_update().get(
                        task=task,
                        user=user
                    )
                except TaskAssignment.DoesNotExist:
                    error_message = 'User is not assigned to this task'
                    error_logger.error(error_message, extra={
                        'user': request.user,
                        'action': 'unassign',
                        'object_id': task_id,
                        'object_type': 'Task',
                        'view_name': self.__class__.__name__,
                    })
                    return Response({'error': error_message}, status=status.HTTP_404_NOT_FOUND)

                # ---------- DELETE ASSIGNMENT ----------
                assignment.delete()

                # ---------- DECREMENT EVENT COUNTER SAFELY ----------
                if event_task:
                    Event.objects.filter(
                        pk=event_task.pk,
                        numero_integrantes__gt=0
                    ).update(
                        numero_integrantes=F("numero_integrantes") - 1
                    )

                # ---------- SUCCESS RESPONSE ----------
                if event_task and request.user == user and not request.user.is_staff:
                    message = 'You have successfully left the event'
                else:
                    message = 'Task unassigned successfully'

                info_logger.info(
                    f"Task {task_id} unassigned from User {user_id} by User {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'unassign',
                        'object_id': task_id,
                        'object_type': 'Task',
                        'view_name': self.__class__.__name__,
                    }
                )

                return Response({'message': message}, status=status.HTTP_200_OK)

        except Task.DoesNotExist:
            error_message = f'Task with ID {task_id} does not exist'
            error_logger.error(error_message, extra={
                'user': request.user,
                'action': 'unassign',
                'object_id': task_id,
                'object_type': 'Task',
                'view_name': self.__class__.__name__,
            })
            return Response({'error': error_message}, status=status.HTTP_404_NOT_FOUND)

        except User.DoesNotExist:
            error_message = f'User with ID {user_id} does not exist'
            error_logger.error(error_message, extra={
                'user': request.user,
                'action': 'unassign',
                'object_id': task_id,
                'object_type': 'Task',
                'view_name': self.__class__.__name__,
            })
            return Response({'error': error_message}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            error_message = f"Unexpected error unassigning task: {str(e)}"
            error_logger.error(error_message, extra={
                'user': request.user,
                'action': 'unassign',
                'object_id': task_id,
                'object_type': 'Task',
                'view_name': self.__class__.__name__,
                'stack_trace': traceback.format_exc(),
            })
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)


class DeliverTaskView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer"}
                },
                "required": ["task_id"]
            }
        },
        responses={
            200: OpenApiTypes.OBJECT,
            400: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Successful task delivery",
                request_only=True,
                value={"task_id": 42},
            ),
            OpenApiExample(
                name="Success response",
                response_only=True,
                value={"message": "Task delivered successfully"},
            ),
            OpenApiExample(
                name="Error: task_id missing",
                response_only=True,
                value={"error": "Task ID is required"},
            ),
            OpenApiExample(
                name="Error: invalid task",
                response_only=True,
                value={"error": "Invalid task ID: 999"},
            ),
            OpenApiExample(
                name="Error: no assignment",
                response_only=True,
                value={"error": "No task assignment found for user 3 and task 42"},
            ),
            OpenApiExample(
                name="Error: already delivered",
                response_only=True,
                value={"error": "Task has already been delivered"},
            ),
        ],
        operation_id="deliverTask",
        description=(
                "Mark a task as delivered by the authenticated user. "
                "Only users assigned to the task may deliver it. "
                "If the task was previously rejected, this action resets the rejection state."
        ),
    )
    def post(self, request, *args, **kwargs):
        task_id = request.data.get('task_id')

        if not task_id:
            error_message = "Task ID is required"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'deliver',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

        try:
            task = Task.objects.get(id=task_id)
        except Task.DoesNotExist:
            error_message = f"Invalid task ID: {task_id}"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'deliver',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

        user_id = request.user.id

        assignment = TaskAssignment.objects.filter(task=task, user_id=user_id).first()
        if not assignment:
            error_message = f"No task assignment found for user {user_id} and task {task_id}"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'deliver',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

        if assignment.deliver_date:
            error_message = "Task has already been delivered"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'deliver',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

        # Check if the task was previously rejected (rejection_reason and completion_date are filled)
        if assignment.rejection_reason and assignment.completion_date:
            TaskAssignment.objects.filter(task=task, user_id=user_id).update(
                deliver_date=date.today(),
                rejection_reason=None,  # Reset rejection reason
                completion_date=None  # Reset completion date
            )
        else:
            TaskAssignment.objects.filter(task=task, user_id=user_id).update(deliver_date=date.today())

        info_logger.info(
            f"User {user_id} marked task {task_id} as delivered",
            extra={
                'user': request.user,
                'action': 'deliver',
                'object_id': task_id,
                'object_type': 'Task',
                'view_name': self.__class__.__name__,
            }
        )
        return Response({'message': 'Task delivered successfully'}, status=status.HTTP_200_OK)


class CompleteTaskView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer"},
                    "user_id": {"type": "integer"},
                    "completion_date": {"type": "string", "format": "date", "nullable": True},
                    "rejection_reason": {"type": "string", "nullable": True},
                },
                "required": ["task_id", "user_id"]
            }
        },
        responses={
            200: OpenApiTypes.OBJECT,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                name="Mark task as completed",
                request_only=True,
                value={
                    "task_id": 42,
                    "user_id": 3
                }
            ),
            OpenApiExample(
                name="Reject task",
                request_only=True,
                value={
                    "task_id": 42,
                    "user_id": 3,
                    "rejection_reason": "Not enough detail"
                }
            ),
            OpenApiExample(
                name="Success response - completed",
                response_only=True,
                value={"message": "Task completed successfully"},
            ),
            OpenApiExample(
                name="Success response - rejected",
                response_only=True,
                value={"message": "Task rejected successfully"},
            ),
            OpenApiExample(
                name="Error: missing task_id",
                response_only=True,
                value={"error": "Task ID is required"},
            ),
            OpenApiExample(
                name="Error: task does not exist",
                response_only=True,
                value={"error": "Invalid task ID: 999"},
            ),
            OpenApiExample(
                name="Error: missing user_id",
                response_only=True,
                value={"error": "User ID is required for staff users"},
            ),
            OpenApiExample(
                name="Error: no deliver_date",
                response_only=True,
                value={"error": "Task cannot be completed without a deliver_date"},
            ),
            OpenApiExample(
                name="Error: unauthorized user",
                response_only=True,
                value={"error": "Only staff users can complete or reject tasks"},
            ),
        ],
        operation_id="completeOrRejectTask",
        description=(
                "Marks a task as completed or rejected by a staff user. "
                "Requires both `task_id` and `user_id`. "
                "If a `rejection_reason` is provided, the task is rejected, and the user may re-deliver it."
        )
    )
    def post(self, request, *args, **kwargs):
        task_id = request.data.get('task_id')

        if not task_id:
            error_message = "Task ID is required"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'complete',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

        try:
            task = Task.objects.get(id=task_id)
        except Task.DoesNotExist:
            error_message = f"Invalid task ID: {task_id}"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'complete',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

        if not request.user.is_staff:
            error_message = "Only staff users can complete or reject tasks"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'complete',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

        user_id = request.data.get('user_id')
        if not user_id:
            error_message = "User ID is required for staff users"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'complete',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            error_message = f"Invalid user ID: {user_id}"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'complete',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

        assignment = TaskAssignment.objects.filter(task=task, user=user).first()
        if not assignment:
            error_message = f"No task assignment found for user {user_id} and task {task_id}"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'complete',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

        if not assignment.deliver_date:
            error_message = "Task cannot be completed without a deliver_date"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'complete',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

        rejection_reason = request.data.get('rejection_reason')
        completion_date = request.data.get('completion_date') or date.today()

        if rejection_reason:
            TaskAssignment.objects.filter(task=task, user=user).update(
                rejection_reason=rejection_reason,
                completion_date=completion_date,
                deliver_date=None  # Allow user to resubmit
            )
            info_logger.info(
                f"Staff {request.user.id} rejected task {task_id} for user {user_id}",
                extra={
                    'user': request.user,
                    'action': 'reject',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': 'Task rejected successfully'}, status=status.HTTP_200_OK)
        else:
            TaskAssignment.objects.filter(task=task, user=user).update(completion_date=completion_date)
            info_logger.info(
                f"Staff {request.user.id} marked task {task_id} as completed for user {user_id}",
                extra={
                    'user': request.user,
                    'action': 'complete',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': 'Task completed successfully'}, status=status.HTTP_200_OK)