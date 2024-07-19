import os
from datetime import date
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

from .models import Task, NormalTask, PunctualTask, Event, TaskAssignment, Objective
from .serializers import NormalTaskSerializer, PunctualTaskSerializer, EventSerializer, TaskSerializer, \
    ObjectiveSerializer
from .models import UserProfile
from .serializers import UserProfileSerializer, UserSerializer

# Configure logger
logger = logging.getLogger(__name__)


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
        profiles = self.get_object(request)
        serializer = self.get_serializer(profiles, many=True)

        return Response(serializer.data)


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
        users = self.get_object(request)
        serializer = self.get_serializer(users, many=True)

        return Response(serializer.data)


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
                if task_id not in task_assignments_mapping:
                    task_assignments_mapping[task_id] = []
                task_assignments_mapping[task_id].append({
                    'user_id': user_id,
                    'assignment_date': assignment.assignment_date,
                    'completion_date': assignment.completion_date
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
                                'completion_date': user_assignment['completion_date']
                            }

            response_data = {
                'normal_tasks': normal_task_serializer.data,
                'punctual_tasks': punctual_task_serializer.data,
                'events': event_serializer.data,
            }

            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {'error': str(e)}, status=status.HTTP_400_BAD_REQUEST
            )


class CreateNormalTaskView(generics.CreateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = NormalTask.objects.all()
    serializer_class = NormalTaskSerializer

    def create(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can create tasks'}, status=status.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)


class CreatePunctualTaskView(generics.CreateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = PunctualTask.objects.all()
    serializer_class = PunctualTaskSerializer

    def create(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can create tasks'}, status=status.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)


class CreateEventView(generics.CreateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    def create(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can create tasks'}, status=status.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)


class UpdateNormalTaskView(generics.UpdateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = NormalTask.objects.all()
    serializer_class = NormalTaskSerializer

    def update(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can update tasks'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)


class UpdatePunctualTaskView(generics.UpdateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = PunctualTask.objects.all()
    serializer_class = PunctualTaskSerializer

    def update(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can update tasks'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)


class UpdateEventView(generics.UpdateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    def update(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can update tasks'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)


class DeleteNormalTaskView(generics.DestroyAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = NormalTask.objects.all()

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can delete tasks'}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)


class DeletePunctualTaskView(generics.DestroyAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = PunctualTask.objects.all()

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can delete tasks'}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)


class DeleteEventView(generics.DestroyAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Event.objects.all()

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can delete tasks'}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)


class ObjectiveView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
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
                'name': objective.name,
                'description': objective.description,
                'user': objective.user.id,
                'tasks': [task.id for task in Task.objects.filter(objective=objective)]
            })

        return Response(response_data, status=status.HTTP_200_OK)


class ObjectiveAndTaskView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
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
            tasks = Task.objects.filter(objective=objective)
            task_serializer = TaskSerializer(tasks, many=True)
            response_data.append({
                'id': objective.id,
                'name': objective.name,
                'description': objective.description,
                'user': objective.user.id,
                'tasks': task_serializer.data
            })

        return Response(response_data, status=status.HTTP_200_OK)


class CreateObjectiveView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def post(self, request):
        serializer = ObjectiveSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)  # Assign the objective to the request user
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Update Objective
class UpdateObjectiveView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def put(self, request, pk):
        objective = get_object_or_404(Objective, pk=pk)
        if request.user != objective.user and not request.user.is_staff:
            return Response(status=status.HTTP_403_FORBIDDEN)
        serializer = ObjectiveSerializer(objective, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Delete Objective
class DeleteObjectiveView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def delete(self, request, pk):
        objective = get_object_or_404(Objective, pk=pk)
        if request.user != objective.user and not request.user.is_staff:
            return Response(status=status.HTTP_403_FORBIDDEN)
        objective.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class AssignTaskView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        task_id = request.data.get('task_id')
        user_id = request.data.get('user_id')
        objective_id = request.data.get('objective_id')
        assignment_date = request.data.get('assignment_date') or date.today()

        if not task_id or not user_id or not objective_id:
            return Response({'error': 'Task ID, User ID, and Objective ID are required'},
                            status=status.HTTP_400_BAD_REQUEST)

        task = Task.objects.get(id=task_id)
        user = User.objects.get(id=user_id)
        objective = Objective.objects.get(id=objective_id)

        if task is None or user is None or objective is None:
            return Response({'error': 'Invalid task, user, or objective ID'}, status=status.HTTP_400_BAD_REQUEST)

        if isinstance(task, Event):
            if TaskAssignment.objects.filter(task=task).count() >= task.limite_integrantes:
                return Response({'error': 'Event is full'}, status=status.HTTP_400_BAD_REQUEST)
            if request.user == user:
                TaskAssignment.objects.create(task=task, user=user, objective=objective,
                                              assignment_date=assignment_date)
                return Response({'message': 'You have successfully joined the event'}, status=status.HTTP_200_OK)

        if not request.user.is_staff:
            return Response({'error': 'Only staff users can assign tasks'}, status=status.HTTP_403_FORBIDDEN)

        TaskAssignment.objects.create(task=task, user=user, objective=objective, assignment_date=assignment_date)
        return Response({'message': 'Task assigned successfully'}, status=status.HTTP_200_OK)


class UnassignTaskView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        task_id = request.data.get('task_id')
        user_id = request.data.get('user_id')

        if not task_id or not user_id:
            return Response({'error': 'Task ID and User ID are required'}, status=status.HTTP_400_BAD_REQUEST)

        task = Task.objects.get(id=task_id)
        user = User.objects.get(id=user_id)

        if task is None or user is None:
            return Response({'error': 'Invalid task or user ID'}, status=status.HTTP_400_BAD_REQUEST)

        if isinstance(task, Event):
            if request.user == user:
                TaskAssignment.objects.filter(task=task, user=user).delete()
                return Response({'message': 'You have successfully left the event'}, status=status.HTTP_200_OK)

        if not request.user.is_staff:
            return Response({'error': 'Only staff users can unassign tasks'}, status=status.HTTP_403_FORBIDDEN)

        TaskAssignment.objects.filter(task=task, user=user).delete()
        return Response({'message': 'Task unassigned successfully'}, status=status.HTTP_200_OK)


class CompleteTaskView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        task_id = request.data.get('task_id')

        if not task_id:
            return Response({'error': 'Task ID is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            task = Task.objects.get(id=task_id)
        except Task.DoesNotExist:
            return Response({'error': 'Invalid task ID'}, status=status.HTTP_400_BAD_REQUEST)

        if request.user.is_staff:
            user_id = request.data.get('user_id')
            if not user_id:
                return Response({'error': 'User ID is required for staff users'},
                                status=status.HTTP_400_BAD_REQUEST)

            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return Response({'error': 'Invalid user ID'}, status=status.HTTP_400_BAD_REQUEST)

            if not TaskAssignment.objects.filter(task=task, user=user).exists():
                return Response({'error': 'No task assignment found for this user and task'},
                                status=status.HTTP_400_BAD_REQUEST)

            completion_date = request.data.get('completion_date', date.today())
            TaskAssignment.objects.filter(task=task, user=user).update(completion_date=completion_date)
            return Response({'message': 'Task completed successfully'}, status=status.HTTP_200_OK)
        else:
            user_id = request.user.id

            if not TaskAssignment.objects.filter(task=task, user_id=user_id).exists():
                return Response({'error': 'No task assignment found for this user'}, status=status.HTTP_400_BAD_REQUEST)

            completion_date = date.today()
            TaskAssignment.objects.filter(task=task, user_id=user_id).update(completion_date=completion_date)
            return Response({'message': 'Task completed successfully'}, status=status.HTTP_200_OK)


# class CreateTaskView(APIView):
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]
#
#     def post(self, request):
#         user = request.user
#
#         # Strict permission check: only staff users can create tasks
#         if not user.is_staff:
#             return Response(
#                 {'error': 'Only staff users can create tasks'},
#                 status=status.HTTP_403_FORBIDDEN
#             )
#
#         # Ensure 'user' field is present in request body
#         assigned_user_id = request.data.get('user')
#         if not assigned_user_id:
#             return Response(
#                 {'error': 'A valid user ID is required to assign the task'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )
#
#         # Validate assigned user existence
#         try:
#             assigned_user = User.objects.get(pk=assigned_user_id)
#         except User.DoesNotExist:
#             return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Create the task with the assigned user
#         serializer = TaskSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save(user=assigned_user)
#         return Response({'message': 'The task was created successfully!'}, status=status.HTTP_201_CREATED)


# class UpdateTaskView(APIView):
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]
#
#     def put(self, request, task_pk):
#         user = request.user
#         try:
#             task = Task.objects.get(pk=task_pk)
#         except Task.DoesNotExist:
#             return Response({'error': 'Task not found'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Permission check based on user roles and task ownership
#         if not (user.is_staff or task.user == user):
#             return Response(
#                 {'error': 'You are not authorized to update this task'},
#                 status=status.HTTP_403_FORBIDDEN
#             )
#
#         # Special handling for non-staff updating their own task
#         if not user.is_staff and task.user == user:
#             # Check current state and update only if in 'EN_PROCESO' (2)
#             if task.estado == Task.Estado.EN_PROCESO:
#                 task.estado = Task.Estado.COMPLETADO
#                 task.save()
#                 return Response({'message': 'The task was marked as completed!'}, status=status.HTTP_200_OK)
#             else:
#                 estado_name = Task.Estado.choices[task.estado][1]
#                 return Response(
#                     {'error': f'A task in {estado_name} state cannot be completed'},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )
#
#         # Staff or owner updating task
#         serializer = TaskSerializer(task, data=request.data, partial=True)
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#
#         return Response({'message': 'The task was updated successfully!'}, status=status.HTTP_200_OK)

# class DeleteTaskView(APIView):
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]
#
#     def delete(self, request, task_pk):
#         user = request.user
#         try:
#             task = Task.objects.get(pk=task_pk)
#         except Task.DoesNotExist:
#             return Response({'error': 'Task not found'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Permission check based on user roles and task ownership
#         if not user.is_staff:
#             return Response(
#                 {'error': 'You are not authorized to delete this task'},
#                 status=status.HTTP_403_FORBIDDEN
#             )
#
#         task.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)


# class ListEventsView(APIView):
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]
#
#     def get(self, request):
#         user = request.user
#         if user.is_staff:
#             events = Event.objects.all()  # Staff users see all events
#         else:
#             # Filter for non-staff users: exclude inactive events
#             active_states = [Event.Estado.EN_PREPARACION, Event.Estado.ACTIVO, Event.Estado.EN_PROCESO]
#             events = Event.objects.filter(
#                 estado__in=active_states  # Filter by active event state
#             )
#         serializer = EventSerializer(events, many=True)
#         return Response(serializer.data)


# class CreateEventView(APIView):
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]
#
#     def post(self, request):
#         user = request.user
#
#         # Permission check (only staff can create)
#         if not user.is_staff:
#             return Response(
#                 {'error': 'Only staff users can create events'},
#                 status=status.HTTP_403_FORBIDDEN
#             )
#
#         # Remove user assignment logic
#         request.data.pop('user', None)  # Remove 'user' key if present
#         serializer = EventSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#         return Response({'message': 'The event was created successfully!'}, status=status.HTTP_201_CREATED)


# class AssignUserToEventView(APIView):
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]
#
#     def post(self, request, event_pk):
#         user = request.user
#         try:
#             event = Event.objects.get(pk=event_pk)
#         except Event.DoesNotExist:
#             return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Check for staff or self-assignment
#         assigned_user_id = request.data.get('user')
#         if not user.is_staff and not assigned_user_id:
#             # Allow non-staff to assign themselves if no user ID provided
#             assigned_user = user
#         elif not user.is_staff:
#             return Response(
#                 {'error': 'Only staff users can assign other users to events'},
#                 status=status.HTTP_403_FORBIDDEN
#             )
#         else:
#             # Staff user assigning another user, proceed with original logic
#             try:
#                 assigned_user = User.objects.get(pk=assigned_user_id)
#             except User.DoesNotExist:
#                 return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Check event limit
#         if event.user.count() >= event.limite_integrantes:
#             return Response(
#                 {'error': 'Event has reached its participant limit'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )
#
#         # Add user to event (assuming ManyToMany relationship)
#         event.user.add(assigned_user)
#         event.save()  # Might not be necessary, depends on ManyToMany implementation
#         return Response({'message': 'User assigned to event successfully!'}, status=status.HTTP_200_OK)


# class UnAssignUserFromEventView(APIView):
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]
#
#     def delete(self, request, event_pk):
#         try:
#             event = Event.objects.get(pk=event_pk)
#         except Event.DoesNotExist:
#             return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Determine user to unassign
#         user_id_to_unassign = request.data.get('user', request.user.id)
#         # Check for "user" in request body, otherwise use request.user
#
#         # Permission check: staff can unassign any user, others can only unassign themselves
#         if user_id_to_unassign != request.user.id and not request.user.is_staff:
#             return Response(
#                 {'error': 'You do not have permission to unassign other users from events.'},
#                 status=status.HTTP_403_FORBIDDEN
#             )
#
#         try:
#             user_to_unassign = User.objects.get(pk=user_id_to_unassign)
#             event.user.remove(user_to_unassign)  # Remove user from event
#             event.save()
#             return Response(
#                 {'message': f'User {user_to_unassign.username} unassigned from the event successfully!'},
#                 status=status.HTTP_204_NO_CONTENT
#             )
#         except User.DoesNotExist:
#             return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


# class UpdateEventView(APIView):
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]
#
#     def put(self, request, event_pk):
#         user = request.user
#         try:
#             event = Event.objects.get(pk=event_pk)
#         except Event.DoesNotExist:
#             return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Permission check (staff can update any event, user can only update own)
#         if not (user.is_staff or event.user.filter(pk=user.pk).exists()):
#             return Response(
#                 {'error': 'You are not authorized to update this event'},
#                 status=status.HTTP_403_FORBIDDEN)
#
#         serializer = EventSerializer(event, data=request.data, partial=True)
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#         return Response({'message': 'The event was updated successfully!'}, status=status.HTTP_200_OK)


# class DeleteEventView(APIView):
#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]
#
#     def delete(self, request, event_pk):
#         user = request.user
#         try:
#             event = Event.objects.get(pk=event_pk)
#         except Event.DoesNotExist:
#             return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Permission check (staff only)
#         if not user.is_staff:
#             return Response({'error': 'Only staff users can delete events'}, status=status.HTTP_403_FORBIDDEN)
#
#         # Remove event from assigned users (assuming ManyToMany relationship)
#         event.user.clear()  # Clears all assigned users
#
#         event.delete()
#         return Response({'message': 'Event deleted successfully!'}, status=status.HTTP_204_NO_CONTENT)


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
