import traceback

from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.test import APIRequestFactory

from user_app.models import *
from user_app.serializers import *
from user_app.utils import *

from user_app.views.task_management_views import AssignTaskView, UnassignTaskView

class ListObjectiveView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        try:
            user = request.user
            user_id = request.query_params.get('user_id', None)
            objective_id = request.query_params.get('objective_id', None)

            if not user.is_staff:
                objective_ids = TaskAssignment.objects.filter(user=request.user) \
                    .values_list('task__objective_id', flat=True).distinct()
                objectives = Objective.objects.filter(id__in=objective_ids)
            elif user_id and objective_id:
                user = get_object_or_404(User, id=user_id)
                objective_ids = TaskAssignment.objects.filter(user=user) \
                    .values_list('task__objective_id', flat=True).distinct()
                objectives = Objective.objects.filter(id__in=objective_ids, id=objective_id)
            elif user_id:
                user = get_object_or_404(User, id=user_id)
                objective_ids = TaskAssignment.objects.filter(user=user) \
                    .values_list('task__objective_id', flat=True).distinct()
                objectives = Objective.objects.filter(id__in=objective_ids)
            elif objective_id:
                objectives = Objective.objects.filter(id=objective_id)
            else:
                objectives = Objective.objects.all()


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
            objective_id = request.query_params.get('objective_id', None)

            if not user.is_staff:
                objective_ids = TaskAssignment.objects.filter(user=request.user) \
                    .values_list('task__objective_id', flat=True).distinct()
                objectives = Objective.objects.filter(id__in=objective_ids)
                info_logger.info(
                    f"Normal user {user.id} requested its objectives",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Objective',
                        'view_name': self.__class__.__name__,
                    }
                )
            elif user_id and objective_id:
                user = get_object_or_404(User, id=user_id)
                objective_ids = TaskAssignment.objects.filter(user=user) \
                    .values_list('task__objective_id', flat=True).distinct()
                objectives = Objective.objects.filter(id__in=objective_ids, id=objective_id)
                info_logger.info(
                    f"Staff user {user.id} requested objectives for user {user_id} and objective {objective_id}",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Objective',
                        'view_name': self.__class__.__name__,
                    }
                )
            elif user_id:
                user = get_object_or_404(User, id=user_id)
                objective_ids = TaskAssignment.objects.filter(user=user) \
                    .values_list('task__objective_id', flat=True).distinct()
                objectives = Objective.objects.filter(id__in=objective_ids)
                info_logger.info(
                    f"Staff user {user.id} requested objectives for user {user_id}",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Objective',
                        'view_name': self.__class__.__name__,
                    }
                )
            elif objective_id:
                objectives = Objective.objects.filter(id=objective_id)
                info_logger.info(
                    f"Staff user {user.id} requested objectives by objective {objective_id}",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Objective',
                        'view_name': self.__class__.__name__,
                    }
                )
            else:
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
                                'deliver_date': user_assignment['deliver_date'],
                                'completion_date': user_assignment['completion_date'],
                                'rejection_reason': user_assignment['rejection_reason'],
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
