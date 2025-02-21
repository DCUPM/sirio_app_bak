import os
import traceback
from datetime import date
from django.utils import timezone
from uuid import uuid4

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.storage import default_storage
from django.core.validators import FileExtensionValidator
from django.shortcuts import get_object_or_404
from django.utils.log import logging
from rest_framework import exceptions, generics
from rest_framework import status
from rest_framework.generics import RetrieveUpdateAPIView, ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.test import APIRequestFactory

from .models import Task, NormalTask, PunctualTask, Event, TaskAssignment, Objective, Proposal, UserProfileProposal, \
    Overseer, UserProfile
from .serializers import NormalTaskSerializer, PunctualTaskSerializer, EventSerializer, TaskSerializer, \
    ObjectiveSerializer, ProposalSerializer, UserProfileProposalSerializer, UserProfileSerializer, UserSerializer, \
    OverseerSerializer

# Configure logger
logger = logging.getLogger(__name__)
info_logger = logging.getLogger('info_logger')
error_logger = logging.getLogger('error_logger')


class ListUsersProfileView(RetrieveUpdateAPIView):
    queryset = UserProfile.objects.all()
    lookup_field = None
    serializer_class = UserProfileSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self, request):
        # Obtain the authenticated user
        user = request.user

        # Retrieve all user profiles
        profiles = UserProfile.objects.all()

        # Check if the authenticated user has permission to view all profiles
        if not user.is_staff and not user.is_superuser:
            # If not, filter the profiles to only include those owned by the user
            profiles = profiles.filter(user=user)

        return profiles

    def retrieve(self, request, pk=None):
        try:
            profiles = self.get_object(request)
            serializer = self.get_serializer(profiles, many=True)

            # Log successful profile retrieval
            info_logger.info(
                f"User profiles retrieved successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'retrieve',
                    'object_type': 'UserProfile',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(serializer.data)
        except Exception as e:
            # Log error on profile retrieval failure
            error_logger.error(
                f"Error retrieving user profiles: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'retrieve',
                    'object_type': 'UserProfile',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),  # Include stack trace for debugging
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ListUsersAndProfileView(RetrieveUpdateAPIView):
    queryset = User.objects.all()
    lookup_field = None
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self, request):
        # Obtain the authenticated user
        user = request.user

        # Retrieve all users
        users = User.objects.all()

        # Check if the authenticated user has permission to view all profiles
        if not user.is_staff and not user.is_superuser:
            # If not, filter the users to only include those owned by the user
            users = users.filter(profile__user=user)

        return users

    def retrieve(self, request, pk=None):
        try:
            users = self.get_object(request)
            serializer = self.get_serializer(users, many=True)
            # Log successful retrieval
            info_logger.info(
                f"Users and profiles retrieved successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'retrieve',
                    'object_type': 'User',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(serializer.data)
        except Exception as e:
            # Log error on failure
            error_logger.error(
                f"Error retrieving users and profiles: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'retrieve',
                    'object_type': 'User',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),  # Include stack trace for debugging
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class AssignOverseerView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        if not request.user.is_staff or not request.user.is_superuser:
            return Response({"detail": "You do not have permission to perform this action."},
                            status=status.HTTP_403_FORBIDDEN)

        normal_user_id = request.data.get("normal_user_id")
        staff_user_id = request.data.get("staff_user_id")

        if not normal_user_id or not staff_user_id:
            return Response({"detail": "Both normal_user_id and staff_user_id are required."},
                            status=status.HTTP_400_BAD_REQUEST)

        if normal_user_id == staff_user_id:
            return Response({"detail": "normal_user_id and staff_user_id cannot be the same."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            normal_user = UserProfile.objects.get(id=normal_user_id)
            staff_user = UserProfile.objects.get(id=staff_user_id)
        except UserProfile.DoesNotExist:
            return Response({"detail": "One or both users do not exist."},
                            status=status.HTTP_404_NOT_FOUND)

        if normal_user.user.is_staff or normal_user.tipo == UserProfile.Tipo.TUTOR:
            return Response({"detail": "normal_user must not be a staff user or a tutor."},
                            status=status.HTTP_400_BAD_REQUEST)

        if not staff_user.user.is_staff or staff_user.tipo != UserProfile.Tipo.TUTOR:
            return Response({"detail": "staff_user must be a staff user and a tutor."},
                            status=status.HTTP_400_BAD_REQUEST)

        overseer, created = Overseer.objects.get_or_create(normal_user=normal_user, staff_user=staff_user)

        if created:
            return Response(OverseerSerializer(overseer).data, status=status.HTTP_201_CREATED)
        return Response({"detail": "This overseer relationship already exists."},
                        status=status.HTTP_400_BAD_REQUEST)


class UnassignOverseerView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request, *args, **kwargs):
        if not request.user.is_staff or not request.user.is_superuser:
            return Response({"detail": "You do not have permission to perform this action."},
                            status=status.HTTP_403_FORBIDDEN)

        normal_user_id = request.data.get('normal_user_id')
        staff_user_id = request.data.get('staff_user_id')

        # Check if required IDs are provided
        if not normal_user_id or not staff_user_id:
            return Response({"detail": "Both normal_user_id and staff_user_id are required."},
                            status=status.HTTP_400_BAD_REQUEST)

        # Check if IDs are the same
        if normal_user_id == staff_user_id:
            return Response({"detail": "normal_user_id and staff_user_id cannot be the same."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            normal_user = UserProfile.objects.get(id=normal_user_id)
            staff_user = UserProfile.objects.get(id=staff_user_id)
        except UserProfile.DoesNotExist:
            return Response({"detail": "One or both users do not exist."},
                            status=status.HTTP_404_NOT_FOUND)

        # Check if the overseer relationship exists
        try:
            overseer_relationship = Overseer.objects.get(normal_user=normal_user, staff_user=staff_user)
        except Overseer.DoesNotExist:
            return Response({"detail": "Overseer relationship does not exist."},
                            status=status.HTTP_404_NOT_FOUND)

        # Delete the overseer relationship
        overseer_relationship.delete()
        return Response({"detail": "Overseer relationship successfully unassigned."},
                        status=status.HTTP_204_NO_CONTENT)


class ListTasksView(ListAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_staff:
            return Task.objects.filter(
                assignments__user=user
            ).exclude(
                estado=Task.Estado.INACTIVO
            )

        user_id = self.request.data.get('user')
        if user_id and str(user_id).isdigit():
            return Task.objects.filter(
                assignments__user__id=user_id
            ).exclude(
                estado=Task.Estado.INACTIVO
            )

        return Task.objects.all().exclude(estado=Task.Estado.INACTIVO)

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.filter_queryset(self.get_queryset())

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
                                'objective_id': user_assignment['objective_id']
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
        except Exception as e:
            # Log error on task listing failure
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


class ListObjectiveView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        try:
            user = request.user
            user_id = request.query_params.get('user_id', None)

            if user.is_staff and user_id:
                objectives = Objective.objects.filter(user__id=user_id)
            elif user.is_staff:
                objectives = Objective.objects.all()
            else:
                objectives = Objective.objects.filter(user=user)

            response_data = []
            for objective in objectives:
                response_data.append({
                    'id': objective.id,
                    'name': objective.nombre,
                    'description': objective.descripcion,
                    'creation_user': objective.creation_user.id,
                    'creation_date': timezone.localtime(objective.creation_date),
                    'tasks': [task.id for task in Task.objects.filter(objective=objective)]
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

    def get(self, request):
        try:
            user = request.user
            user_id = request.query_params.get('user_id', None)

            # Determine objectives based on staff and user filtering
            if user.is_staff and user_id:
                objectives = Objective.objects.filter(user__id=user_id)
                info_logger.info(
                    f"Staff user {user.id} requested objectives for user {user_id}",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Objective',
                        'view_name': self.__class__.__name__,
                    }
                )
            elif user.is_staff:
                objectives = Objective.objects.all()
                info_logger.info(
                    f"Staff user {user.id} requested all objectives",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Objective',
                        'view_name': self.__class__.__name__,
                    }
                )
            else:
                objectives = Objective.objects.filter(user=user)
                info_logger.info(
                    f"User {user.id} requested their own objectives",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Objective',
                        'view_name': self.__class__.__name__,
                    }
                )

            response_data = []

            for objective in objectives:
                tasks = Task.objects.filter(objective=objective)

                # Fetch TaskAssignments for the tasks associated with the current objective
                task_assignments = TaskAssignment.objects.filter(task__in=tasks)
                task_assignments_mapping = {}

                for assignment in task_assignments:
                    task_id = assignment.task.id
                    user_id = assignment.user.id
                    objective_id = assignment.objective.id if assignment.objective else None
                    assignment_date = assignment.assignment_date
                    completion_date = assignment.completion_date

                    if task_id not in task_assignments_mapping:
                        task_assignments_mapping[task_id] = []
                    task_assignments_mapping[task_id].append({
                        'user_id': user_id,
                        'assignment_date': assignment_date,
                        'completion_date': completion_date,
                        'objective_id': objective_id
                    })

                task_serializer = TaskSerializer(tasks, many=True)

                # Modify the structure to include assignment information for each user
                for task in task_serializer.data:
                    task_id = task['id']
                    task['users'] = {}
                    if task_id in task_assignments_mapping:
                        for user_assignment in task_assignments_mapping[task_id]:
                            user_id = user_assignment['user_id']
                            task['users'][user_id] = {
                                'assignment_date': user_assignment['assignment_date'],
                                'completion_date': user_assignment['completion_date'],
                                'objective_id': user_assignment['objective_id']
                            }

                response_data.append({
                    'id': objective.id,
                    'name': objective.nombre,
                    'description': objective.descripcion,
                    'creation_user': objective.creation_user.id,
                    'creation_date': timezone.localtime(objective.creation_date),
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


class AddTaskToObjectiveView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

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

            task.objective = objective
            task.save()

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


class RemoveTaskFromObjectiveView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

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

            if request.user != task.objective.creation_user and not request.user.is_staff:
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

            task.objective = None
            task.save()

            info_logger.info(
                f"Task {task_id} successfully removed from objective by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'remove',
                    'object_id': task_id,
                    'object_type': 'Task',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': 'Task removed from objective successfully'}, status=status.HTTP_200_OK)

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

    def post(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can assign tasks'}, status=status.HTTP_403_FORBIDDEN)

        objective_id = request.data.get('objective_id')
        user_id = request.data.get('user_id')

        if not objective_id or not user_id:
            return Response({'error': 'Objective ID and User ID are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            objective = Objective.objects.get(pk=objective_id)
            user = User.objects.get(pk=user_id)
            tasks = objective.tasks.all()  # Retrieve tasks using the related_name

            factory = APIRequestFactory()
            assign_task_view = AssignTaskView.as_view()

            auth_header = request.headers.get('Authorization')  # Get JWT token from original request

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
                task_request.user = request.user  # Attach the authenticated user
                if auth_header:
                    task_request.META['HTTP_AUTHORIZATION'] = auth_header  # Set JWT token

                response = assign_task_view(task_request)

                if response.status_code != 200:
                    return response  # If one assignment fails, return the error immediately

            return Response({'message': 'All tasks assigned successfully'}, status=status.HTTP_200_OK)

        except Objective.DoesNotExist:
            return Response({'error': f'Objective with ID {objective_id} does not exist'}, status=status.HTTP_404_NOT_FOUND)

        except User.DoesNotExist:
            return Response({'error': f'User with ID {user_id} does not exist'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            return Response({'error': f'Unexpected error: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)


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


class UnassignObjectiveCView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can unassign tasks'}, status=status.HTTP_403_FORBIDDEN)

        objective_id = request.data.get('objective_id')
        user_id = request.data.get('user_id')

        if not objective_id or not user_id:
            return Response({'error': 'Objective ID and User ID are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            objective = Objective.objects.get(pk=objective_id)
            user = User.objects.get(pk=user_id)
            task_assignments = TaskAssignment.objects.filter(task__objective=objective, user=user)

            if not task_assignments.exists():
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
                    return response  # Stop and return error if one unassignment fails

            return Response({'message': 'All tasks unassigned successfully'}, status=status.HTTP_200_OK)

        except Objective.DoesNotExist:
            return Response({'error': f'Objective with ID {objective_id} does not exist'}, status=status.HTTP_404_NOT_FOUND)

        except User.DoesNotExist:
            return Response({'error': f'User with ID {user_id} does not exist'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            return Response({'error': f'Unexpected error: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)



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



class ListProposalView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        try:
            user = request.user

            # Determine proposals based on user type
            if user.is_staff:
                proposals = Proposal.objects.all()
                info_logger.info(
                    f"Staff user {user.id} requested all proposals",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Proposal',
                        'view_name': self.__class__.__name__,
                    }
                )
            else:
                proposals = Proposal.objects.filter(creation_user=user)
                info_logger.info(
                    f"User {user.id} requested their own proposals",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Proposal',
                        'view_name': self.__class__.__name__,
                    }
                )

            # Serialize the proposals
            serializer = ProposalSerializer(proposals, many=True)
            info_logger.info(
                f"Proposals listed successfully for user {user.id}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            error_logger.error(
                f"Error retrieving proposals for user {
                request.user.id if request.user.is_authenticated else 'Unknown'}: {str(e)}",
                extra={
                    'user': request.user if request.user.is_authenticated else None,
                    'action': 'list',
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response(
                {'error': 'Failed to retrieve proposals'}, status=status.HTTP_400_BAD_REQUEST
            )


class CreateProposalView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    queryset = Proposal.objects.all()
    serializer_class = ProposalSerializer

    def create(self, request, *args, **kwargs):
        try:
            response = super().create(request, *args, **kwargs)
            created_proposal_id = response.data.get('id')
            info_logger.info(
                f"Proposal with id {created_proposal_id} created successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_id': created_proposal_id,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return response

        except Exception as e:
            error_logger.error(
                f"Error creating proposal by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to create proposal'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateProposalView(generics.UpdateAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    queryset = Proposal.objects.all()
    serializer_class = ProposalSerializer

    def update(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response(
                {'error': 'Only staff users can update proposals'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            proposal = self.get_object()
            serializer = self.get_serializer(proposal, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            info_logger.info(
                f"Proposal with id {proposal.id} updated successfully by staff user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': proposal.id,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )

            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            error_logger.error(
                f"Error updating proposal by staff user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to update proposal'}, status=status.HTTP_400_BAD_REQUEST)


class DeleteProposalView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def delete(self, request, pk):
        # Check if the user is staff
        if not request.user.is_staff:
            error_logger.error(
                f"Permission denied: Non-staff user {request.user.id} attempted to delete proposal {pk}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Only staff users can delete proposals'}, status=status.HTTP_403_FORBIDDEN)

        try:
            # Fetch the proposal to delete
            proposal = Proposal.objects.get(id=pk)
            proposal.delete()

            info_logger.info(
                f"Proposal {pk} deleted successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': f'Proposal {pk} deleted successfully'}, status=status.HTTP_200_OK)

        except Proposal.DoesNotExist:
            error_logger.error(
                f"Proposal {pk} not found. Deletion attempted by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': f'Proposal {pk} not found'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            error_logger.error(
                f"Error deleting proposal {pk} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to delete proposal'}, status=status.HTTP_400_BAD_REQUEST)


class ListUserProfileProposalsView(ListAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    serializer_class = UserProfileProposalSerializer

    def get_queryset(self):
        user = self.request.user
        queryset = UserProfileProposal.objects.all()

        if not user.is_staff:
            # Restrict to the user's own UserProfileProposals if not staff
            queryset = queryset.filter(user=user)
        else:
            # Apply filters for staff users
            user_id = self.request.query_params.get('user_id')
            proposal_id = self.request.query_params.get('proposal_id')

            if user_id:
                queryset = queryset.filter(user__id=user_id)
            if proposal_id:
                queryset = queryset.filter(proposal__id=proposal_id)

        return queryset

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            serializer = self.get_serializer(queryset, many=True)

            # Log successful listing
            info_logger.info(
                f"UserProfileProposals listed successfully for user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            # Log error on listing failure
            error_logger.error(
                f"Error listing UserProfileProposals for user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),  # Include stack trace for debugging
                }
            )
            return Response({'error': 'Failed to retrieve UserProfileProposals'}, status=status.HTTP_400_BAD_REQUEST)


class CreateUserProfileProposalView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    serializer_class = UserProfileProposalSerializer

    def create(self, request, *args, **kwargs):
        proposal_id = None
        try:
            proposal_id = self.kwargs.get('pk')

            if not proposal_id:
                error_logger.error(
                    "Missing proposal_id in the URL",
                    extra={
                        'user': request.user,
                        'action': 'create',
                        'object_type': 'UserProfileProposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': 'proposal_id is required in the URL'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                proposal = Proposal.objects.get(id=proposal_id)
            except Proposal.DoesNotExist:
                error_logger.error(
                    f"Proposal with id {proposal_id} does not exist",
                    extra={
                        'user': request.user,
                        'action': 'create',
                        'object_type': 'UserProfileProposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': f'Proposal with id {proposal_id} does not exist'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Add the proposal ID to the request data
            data = request.data.copy()
            data['proposal'] = proposal_id
            data['user'] = request.user.id  # Ensure the user is added to the proposal

            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)

            created_proposal_id = serializer.data.get('id')
            info_logger.info(
                f"UserProfileProposal with id {created_proposal_id} created successfully for \
                Proposal {proposal_id} by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_id': created_proposal_id,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

        except Exception as e:
            error_logger.error(
                f"Error creating UserProfileProposal for Proposal {proposal_id} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to create UserProfileProposal'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateUserProfileProposalView(generics.UpdateAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    serializer_class = UserProfileProposalSerializer
    queryset = UserProfileProposal.objects.all()

    def update(self, request, *args, **kwargs):
        proposal_id = self.kwargs.get('pk1')
        user_profile_proposal_id = self.kwargs.get('pk2')

        try:
            try:
                proposal = Proposal.objects.get(id=proposal_id)
            except Proposal.DoesNotExist:
                error_logger.error(
                    f"Proposal {proposal_id} not found. Update attempted for UserProfileProposal {user_profile_proposal_id} by user {request.user.id}.",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_id': proposal_id,
                        'object_type': 'Proposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': f"Proposal with id {proposal_id} does not exist."},
                    status=status.HTTP_404_NOT_FOUND
                )

            try:
                user_profile_proposal = UserProfileProposal.objects.get(id=user_profile_proposal_id, proposal=proposal)
            except UserProfileProposal.DoesNotExist:
                error_logger.error(
                    f"UserProfileProposal {user_profile_proposal_id} not found for Proposal {proposal_id}. Update attempted by user {request.user.id}.",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_id': user_profile_proposal_id,
                        'object_type': 'UserProfileProposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': f"UserProfileProposal with id {user_profile_proposal_id} for Proposal {proposal_id} does not exist."},
                    status=status.HTTP_404_NOT_FOUND
                )

            if proposal.status != 0:  # Assuming '0' is the unvalidated state
                error_logger.error(
                    f"Attempt to update validated UserProfileProposal {user_profile_proposal_id} under Proposal {proposal_id} by user {request.user.id}.",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_id': user_profile_proposal_id,
                        'object_type': 'UserProfileProposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': 'Cannot update a validated proposal.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            if not request.user.is_staff and user_profile_proposal.user != request.user:
                error_logger.error(
                    f"Permission denied: User {request.user.id} attempted to update UserProfileProposal {user_profile_proposal_id} under Proposal {proposal_id} without authorization.",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_id': user_profile_proposal_id,
                        'object_type': 'UserProfileProposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': 'You do not have permission to update this proposal.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            # partial=True becouse the proposal id ('proposal') is required by the model, as it comes inside the
            # user_profile_proposal instead of the request.data
            serializer = self.get_serializer(user_profile_proposal, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            info_logger.info(
                f"UserProfileProposal {user_profile_proposal_id} under Proposal {proposal_id} updated successfully by user {request.user.id}.",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': user_profile_proposal_id,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(serializer.data)

        except Exception as e:
            error_logger.error(
                f"Error updating UserProfileProposal {user_profile_proposal_id} under Proposal {proposal_id} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': user_profile_proposal_id,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to update UserProfileProposal'}, status=status.HTTP_400_BAD_REQUEST)


class DeleteUserProfileProposalView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def delete(self, request, pk1, pk2):
        if not request.user.is_staff:
            error_logger.error(
                f"Permission denied: Non-staff user {request.user.id} attempted to delete UserProfileProposal {pk2} from proposal {pk1}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk2,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Only staff users can delete UserProfileProposals'}, status=status.HTTP_403_FORBIDDEN)

        try:
            user_profile_proposal = UserProfileProposal.objects.get(id=pk2)
            user_profile_proposal.delete()

            info_logger.info(
                f"UserProfileProposal {pk2} deleted successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk2,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': f'UserProfileProposal {pk2} deleted successfully'}, status=status.HTTP_200_OK)

        except UserProfileProposal.DoesNotExist:
            error_logger.error(
                f"UserProfileProposal {pk2} not found. Deletion attempted by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk2,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': f'UserProfileProposal {pk2} not found'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            error_logger.error(
                f"Error deleting UserProfileProposal {pk2} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk2,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to delete UserProfileProposal'}, status=status.HTTP_400_BAD_REQUEST)


def sanitize_filename(filename):
    # Get the filename and extension separately
    base, ext = os.path.splitext(filename)

    # Replace invalid characters with underscores
    allowed_chars = "-_.()[]{}#@&+,$!%*:;'"
    sanitized_base = "".join(c for c in base if c.isalnum() or c in allowed_chars)

    # Extract original extension (if available)
    original_filename, original_ext = os.path.splitext(filename)

    # Use the more reliable extension if available
    return f"{sanitized_base}{original_ext if original_ext else ext}"


class UpdateProfilePictureView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def post(self, request):
        user = request.user
        profile = user.userprofile

        # Access uploaded file and inspect its content
        uploaded_file = request.FILES.get('profile_picture')
        sanitized_filename: str = sanitize_filename(uploaded_file.name)
        uploaded_file.name = sanitized_filename
        logger.info(f"Uploaded file details: {uploaded_file}")  # Log uploaded file details
        logger.info(f"Uploaded file details: {uploaded_file.content_type}")  # Log content type
        logger.info(f"Sanitized filename: {sanitized_filename}")

        # Security checks
        if not uploaded_file.content_type.startswith('image/'):
            return Response({'error': 'Only image files are allowed'}, status=status.HTTP_400_BAD_REQUEST)

        # Validate file extension (optional)
        allowed_extensions = ['jpg', 'jpeg', 'png']
        validator = FileExtensionValidator(allowed_extensions=allowed_extensions)
        try:
            validator(uploaded_file)
        except exceptions.ValidationError:
            return Response(
                {'error': 'Invalid file extension. Only JPEG and PNG allowed'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate file size (adjust limit as needed)
        if uploaded_file.size > 1048576:  # 1 MB
            return Response({'error': 'Image size exceeds limit of 1 MB'}, status=status.HTTP_400_BAD_REQUEST)

        content_type = uploaded_file.content_type.split('/')[1]  # Extract content type

        # Generate unique filename with user ID and timestamp
        unique_filename = f'{user.id}_{uuid4().hex}.{content_type}'

        # Update the uploaded file name (use the generated filename)
        uploaded_file.name = unique_filename

        # Check if an existing profile picture exists
        if profile.profile_picture:
            # Log deletion of existing image with full path
            logger.info(f"Deleting existing profile picture: {profile.profile_picture.path}")

            # Delete the existing image file using full path from model attribute
            try:
                default_storage.delete(profile.profile_picture.path)
            except Exception as e:
                logger.error(f"Error deleting profile picture with default_storage: {e}")
                # Handle deletion failure (consider raising an exception or other actions)
                raise ValueError("Failed to delete existing profile picture")

        # Assign uploaded file directly to the field
        profile.profile_picture = uploaded_file

        profile.save()

        # Return success response
        return Response({'message': 'Profile picture updated successfully'})


class RetrieveDefaultProfilePicturesView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        user = request.user

        # Retrieve image filenames from the folder
        default_images_path = 'images/default_images/'  # Adjust path as needed
        directories, filenames = default_storage.listdir(default_images_path)

        # Construct image URLs using MEDIA_URL
        image_urls = [
            f'{settings.MEDIA_URL}{default_images_path}{filename}'
            for filename in filenames
        ]

        # Return response with cleaned URLs
        return Response({'images': image_urls})
