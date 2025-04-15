import traceback
from datetime import date

from rest_framework import generics
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication

from user_app.models import *
from user_app.serializers import *
from user_app.utils import *

class ListTasksView(ListAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        tasks = Task.objects.all().exclude(estado=Task.Estado.INACTIVO)

        if not user.is_staff:
            return tasks.filter(assignments__user=user)

        return tasks

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.filter_queryset(self.get_queryset())
            user_id = request.query_params.get('user_id', None)
            show_profile = request.query_params.get('show_profile', 'false').lower() == 'true'

            if user_id is not None:
                queryset = queryset.filter(assignments__user__id=user_id)

            # Fetch all TaskAssignments for the tasks in the queryset
            task_assignments = TaskAssignment.objects.filter(task__in=queryset)
            task_assignments_mapping = {}

            if show_profile:
                user_ids = set(a.user.id for a in task_assignments)
                user_profiles = UserProfile.objects.filter(user__id__in=user_ids)
                user_profile_map = {profile.user.id: UserProfileSerializer(profile).data for profile in user_profiles}
            else:
                user_profile_map = {}

            # Fetch all TaskAssignments for the tasks in the queryset
            task_assignments = TaskAssignment.objects.filter(task__in=queryset)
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


class ListTaskAndUserProfileView(ListTasksView):
    def list(self, request, *args, **kargs):
        try:
            queryset = self.filter_queryset(self.get_queryset())
            user_id = request.query_params.get('user_id', None)
            show_profile = request.query_params.get('show_profile', 'false').lower() == 'true'

            if user_id is not None:
                queryset = queryset.filter(assignments__user__id=user_id)

            # Fetch all TaskAssignments for the tasks in the queryset
            task_assignments = TaskAssignment.objects.filter(task__in=queryset)
            task_assignments_mapping = {}

            if show_profile:
                user_ids = set(a.user.id for a in task_assignments)
                user_profiles = UserProfile.objects.filter(user__id__in=user_ids)
                user_profile_map = {profile.user.id: UserProfileSerializer(profile).data for profile in user_profiles}
            else:
                user_profile_map = {}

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

    def post(self, request, *args, **kwargs):
        task_id = request.data.get('task_id')
        user_id = request.data.get('user_id')

        try:
            # objective_id = request.data.get('objective_id')
            task = Task.objects.get(pk=task_id)
            objective_id = task.objective.id if task.objective else None
            assignment_date = request.data.get('assignment_date') or date.today()

            if not task_id or not user_id:
                error_message = 'Task ID and User ID are required'
                error_logger.error(
                    error_message,
                    extra={
                        'user': request.user,
                        'action': 'assign',
                        'object_id': task_id,
                        'object_type': 'Task',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

            user = User.objects.get(id=user_id)

            # For tasks without objectives, objective_id can be None
            objective = Objective.objects.get(id=objective_id) if objective_id else None

            if isinstance(task, Event):
                if TaskAssignment.objects.filter(task=task).count() >= task.limite_integrantes:
                    error_message = 'Event is full'
                    error_logger.error(
                        error_message,
                        extra={
                            'user': request.user,
                            'action': 'assign',
                            'object_id': task_id,
                            'object_type': 'Event',
                            'view_name': self.__class__.__name__,
                        }
                    )
                    return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)
                if request.user == user:
                    TaskAssignment.objects.create(task=task, user=user, objective=objective,
                                                  assignment_date=assignment_date)
                    info_logger.info(
                        f"User {request.user.id} joined event {task_id} successfully",
                        extra={
                            'user': request.user,
                            'action': 'join',
                            'object_id': task_id,
                            'object_type': 'Event',
                            'view_name': self.__class__.__name__,
                        }
                    )
                    return Response({'message': 'You have successfully joined the event'}, status=status.HTTP_200_OK)

            if not request.user.is_staff:
                error_message = 'Only staff users can assign tasks'
                error_logger.error(
                    error_message,
                    extra={
                        'user': request.user,
                        'action': 'assign',
                        'object_id': task_id,
                        'object_type': 'Task',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

            TaskAssignment.objects.create(task=task, user=user, objective=objective, assignment_date=assignment_date)
            info_logger.info(
                f"Task {task_id} assigned to User {user_id} successfully by Staff {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'assign',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': 'Task assigned successfully'}, status=status.HTTP_200_OK)

        except Task.DoesNotExist:
            error_message = f'Task with ID {task_id} does not exist'
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'assign',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_404_NOT_FOUND)

        except User.DoesNotExist:
            error_message = f'User with ID {user_id} does not exist'
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'assign',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            error_message = f"Unexpected error assigning task: {str(e)}"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'assign',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)


class UnassignTaskView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        task_id = request.data.get('task_id')
        user_id = request.data.get('user_id')

        try:
            if not task_id or not user_id:
                error_message = 'Task ID and User ID are required'
                error_logger.error(
                    error_message,
                    extra={
                        'user': request.user,
                        'action': 'unassign',
                        'object_id': task_id,
                        'object_type': 'Task',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

            task = Task.objects.get(id=task_id)
            user = User.objects.get(id=user_id)

            if isinstance(task, Event):
                if request.user == user:
                    TaskAssignment.objects.filter(task=task, user=user).delete()
                    info_logger.info(
                        f"User {request.user.id} successfully left event {task_id}",
                        extra={
                            'user': request.user,
                            'action': 'leave',
                            'object_id': task_id,
                            'object_type': 'Event',
                            'view_name': self.__class__.__name__,
                        }
                    )
                    return Response({'message': 'You have successfully left the event'}, status=status.HTTP_200_OK)

            if not request.user.is_staff:
                error_message = 'Only staff users can unassign tasks'
                error_logger.error(
                    error_message,
                    extra={
                        'user': request.user,
                        'action': 'unassign',
                        'object_id': task_id,
                        'object_type': 'Task',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

            TaskAssignment.objects.filter(task=task, user=user).delete()
            info_logger.info(
                f"Task {task_id} unassigned from User {user_id} by Staff {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': 'Task unassigned successfully'}, status=status.HTTP_200_OK)

        except Task.DoesNotExist:
            error_message = f'Task with ID {task_id} does not exist'
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_404_NOT_FOUND)

        except User.DoesNotExist:
            error_message = f'User with ID {user_id} does not exist'
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': error_message}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            error_message = f"Unexpected error unassigning task: {str(e)}"
            error_logger.error(
                error_message,
                extra={
                    'user': request.user,
                    'action': 'unassign',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)


class DeliverTaskView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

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