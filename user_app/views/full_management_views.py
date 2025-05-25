import json
import traceback

from rest_framework import generics
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.core.validators import validate_email
from django.core.exceptions import ValidationError as DjangoValidationError
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ObjectDoesNotExist
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.test import APIRequestFactory, force_authenticate
from django.test.client import RequestFactory

from user_app.utils import *

from dj_rest_auth.registration.views import RegisterView
from user_app.views.user_management_views import UpdateUserProfileView, AssignOverseerView
from user_app.views.objective_management_views import AssignObjectiveCView, CreateObjectiveView, UpdateObjectiveView
from user_app.views.task_management_views import AssignTaskView, CreateNormalTaskView, CreatePunctualTaskView, \
                                                 CreateEventView, UpdateNormalTaskView, UpdatePunctualTaskView, \
                                                 UpdateEventView

class WrapRegisterUserView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            data = request.data
            username = data.get("username")
            email = data.get("email")
            password1 = data.get("password1")
            password2 = data.get("password2")
            profile_data = data.get("profile", {})
            nif_dni_value = profile_data.get("dni_nie_pasaporte", None)
            tipo = profile_data.get("tipo", None)

            if not username or not email:
                return Response({'error': 'Username and email are required'}, status=status.HTTP_400_BAD_REQUEST)

            if tipo not in [0, 1]:
                return Response({'error': 'Invalid tipo value; must be 0 or 1'}, status=status.HTTP_400_BAD_REQUEST)

            if tipo == 0 and not request.user.is_staff:
                return Response({'error': 'Only staff or admin can register normal users'}, status=status.HTTP_403_FORBIDDEN)

            if tipo == 1 and not request.user.is_superuser:
                return Response({'error': 'Only admin users can register staff users'}, status=status.HTTP_403_FORBIDDEN)

            factory = RequestFactory()
            api_factory = APIRequestFactory()
            auth_header = request.headers.get('Authorization')
            register_view = RegisterView().as_view()
            update_profile_view = UpdateUserProfileView().as_view()

            register_request = factory.post('/token-based-register/', json.dumps({
                "username": username,
                "email": email,
                "password1": password1,
                "password2": password2
            }), content_type='application/json')
            register_request.user = request.user

            if auth_header:
                register_request.META['HTTP_AUTHORIZATION'] = auth_header

            try:
                username_email_exists(username=username, email=email)
            except Exception as e:
                if "user_error" in str(e):
                    raise Exception(str(e))
                else:
                    raise

            try:
                validate_nif_dni(nif_dni_value)
            except ValueError as e:
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

            try:
                response = register_view(register_request)
                data = getattr(response, 'data', {})
                if response.status_code not in [200, 201]:
                    return Response({'error': data}, status=response.status_code)

                user_id = getattr(response, 'data', {}).get('pk')
                user_token = getattr(response, 'data', {}).get('access')
                user = User.objects.get(id=user_id)

            except AttributeError as e:
                if "'Request' object has no attribute 'session'" in str(e):
                    try:
                        user = User.objects.get(Q(username=username) | Q(email=email))
                        user_id = user.id
                        user_token = None
                    except ObjectDoesNotExist:
                        return Response({'error': 'User creation succeeded but ID retrieval failed'}, status=500)
                else:
                    raise

            user.is_staff = (tipo == 1)
            user.save()

            update_request = api_factory.patch(f'/update-profile/{user_id}/', {
                "email": email,
                "first_name": data.get("first_name", ""),
                "last_name": data.get("last_name", ""),
                "profile": profile_data
            }, format='json')
            force_authenticate(update_request, user=request.user)

            if user_token:
                update_request.META['HTTP_AUTHORIZATION'] = f"Bearer {user_token}"

            update_response = update_profile_view(update_request, user_id=user_id)

            if update_response.status_code not in [200]:
                return Response({'error': str(getattr(update_response, 'data', ''))}, status=update_response.status_code)

            info_logger.info(
                f"User {user.id} created successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'register',
                    'object_id': user.id,
                    'object_type': 'User',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'profile': getattr(update_response, 'data', {}),
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            error_logger.error(
                f"Error while registering user: {str(e)} - Requested by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'register',
                    'object_id': None,
                    'object_type': 'User',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class WrapUpdateUserView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def patch(self, request, user_id):
        try:
            data = request.data
            profile_data = data.get("profile", {})
            nif_dni_value = profile_data.get("dni_nie_pasaporte", None)
            tipo = profile_data.get("tipo", None)

            try:
                user = User.objects.get(id=user_id)
            except ObjectDoesNotExist:
                return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

            if tipo == 0 and not request.user.is_staff and str(user_id) != str(request.user.id):
                return Response({'error': 'Only staff or admin can update normal users'}, status=status.HTTP_403_FORBIDDEN)

            if tipo == 1 and not request.user.is_superuser and str(user_id) != str(request.user.id):
                return Response({'error': 'Only admin users can update staff users'}, status=status.HTTP_403_FORBIDDEN)

            if nif_dni_value:
                try:
                    validate_nif_dni(nif_dni_value)
                except ValueError as e:
                    return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

            user.is_staff = (tipo == 1)

            if "first_name" in data:
                user.first_name = data["first_name"]
            if "last_name" in data:
                user.last_name = data["last_name"]

            # Email validation
            new_email = data.get("email")
            if new_email:
                try:
                    validate_email(new_email)
                    user.email = new_email
                except DjangoValidationError as e:
                    return Response({'error': f'Invalid email: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

            # Password validation
            new_password = data.get("password1")
            rep_new_password = data.get("password2")
            if new_password:
                if not rep_new_password:
                    return Response({'error': 'Password confirmation is required'}, status=status.HTTP_400_BAD_REQUEST)
                if new_password != rep_new_password:
                    return Response({'error': 'Passwords do not match'}, status=status.HTTP_400_BAD_REQUEST)
                try:
                    validate_password(new_password, user=user)
                    user.set_password(new_password)
                except DjangoValidationError as e:
                    return Response({'error': e.messages}, status=status.HTTP_400_BAD_REQUEST)

            user.save()

            api_factory = APIRequestFactory()
            update_profile_view = UpdateUserProfileView().as_view()

            update_request = api_factory.patch(f'/update-profile/{user.id}/', {
                "email": data.get("email", user.email),
                "first_name": data.get("first_name", user.first_name),
                "last_name": data.get("last_name", user.last_name),
                "profile": profile_data
            }, format='json')
            force_authenticate(update_request, user=request.user)

            update_response = update_profile_view(update_request, user_id=user.id)

            if update_response.status_code not in [200]:
                return Response({'error': str(getattr(update_response, 'data', ''))}, status=update_response.status_code)

            info_logger.info(
                f"User {user.id} updated successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': user.id,
                    'object_type': 'User',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'profile': getattr(update_response, 'data', {}),
            }, status=status.HTTP_200_OK)
        except Exception as e:
            error_logger.error(
                f"User {user_id} update error: {str(e)} - Requested by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': user_id,
                    'object_type': 'Objective',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class FullUserCView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'error': 'Only staff users can perform this operation'}, status=status.HTTP_403_FORBIDDEN)

        users_data = request.data
        if not isinstance(users_data, list):
            return Response({'error': 'Request body must be a list of users'}, status=status.HTTP_400_BAD_REQUEST)

        factory = APIRequestFactory()
        created_users = []
        errors = []

        auth_header = request.headers.get('Authorization')

        register_view = WrapRegisterUserView.as_view()
        update_view = WrapUpdateUserView.as_view()
        assign_objective_view = AssignObjectiveCView.as_view()
        assign_task_view = AssignTaskView.as_view()

        for user_data in users_data:
            username = user_data.get("username")
            email = user_data.get("email")

            if not username or not email:
                errors.append({'error': 'Username and email are required', 'data': user_data})
                continue

            # Try to create or update the user
            try:
                user = User.objects.get(Q(username=username) | Q(email=email))
                is_new_user = False
                view_to_call = update_view
                view_request = factory.patch(
                    '/wrap-user/',
                    data=json.dumps(user_data),
                    content_type='application/json'
                )
                force_authenticate(view_request, user=request.user)
                if auth_header:
                    view_request.META['HTTP_AUTHORIZATION'] = auth_header
                response = view_to_call(view_request, user_id=user.id)
            except ObjectDoesNotExist:
                is_new_user = True
                view_to_call = register_view
                view_request = factory.post(
                    '/wrap-user/',
                    data=json.dumps(user_data),
                    content_type='application/json'
                )
                force_authenticate(view_request, user=request.user)
                if auth_header:
                    view_request.META['HTTP_AUTHORIZATION'] = auth_header
                response = view_to_call(view_request)

            if response.status_code not in [200, 201]:
                errors.append({'error': str(getattr(response, 'data', '')), 'data': user_data})
                continue

            user_id = getattr(response, 'data', {}).get('user_id')
            username = getattr(response, 'data', {}).get('username')
            created_users.append({'user_id': user_id, 'username': username, 'new': is_new_user})

            # ✅ Assign Objectives
            for obj in user_data.get('objectives', []):
                obj_request = factory.post('/assign-objective/', {
                    'objective_id': obj,
                    'user_id': user_id
                }, format='json')
                force_authenticate(obj_request, user=request.user)
                if auth_header:
                    obj_request.META['HTTP_AUTHORIZATION'] = auth_header

                obj_response = assign_objective_view(obj_request)

                if obj_response.status_code != 200:
                    error_data = getattr(obj_response, 'data', '')
                    if isinstance(error_data, dict) and 'error' in error_data:
                        error_message = error_data['error']
                    else:
                        error_message = error_data

                    errors.append({
                        'error': error_message,
                        'task_id': obj
                    })

            # ✅ Assign Tasks
            for task in user_data.get('tasks', []):
                task_request = factory.post('/assign-task/', {
                    'task_id': task,
                    'user_id': user_id
                }, format='json')
                force_authenticate(task_request, user=request.user)
                if auth_header:
                    task_request.META['HTTP_AUTHORIZATION'] = auth_header

                task_response = assign_task_view(task_request)

                if task_response.status_code != 200:
                    error_data = getattr(task_response, 'data', '')
                    if isinstance(error_data, dict) and 'error' in error_data:
                        error_message = error_data['error']
                    else:
                        error_message = error_data
                    errors.append({
                        'error': error_message,
                        'task_id': task
                    })

            # ✅ Assign Overseers
            for overseer in user_data.get('overseers', []):
                overseer_request = factory.post('/assign-overseer/', {
                    'normal_user_id': user_id,
                    'staff_user_id': overseer
                }, format='json')
                force_authenticate(overseer_request, user=request.user)
                if auth_header:
                    overseer_request.META['HTTP_AUTHORIZATION'] = auth_header

                overseer_response = AssignOverseerView.as_view()(overseer_request)

                if overseer_response.status_code not in [200, 201]:
                    errors.append({
                        'error': getattr(overseer_response, 'data', ''),
                        'normal_user_id': user_id,
                        'staff_user_id': overseer
                    })

        return Response({
            'created_or_updated_users': created_users,
            'errors': errors
        }, status=status.HTTP_207_MULTI_STATUS)


class FullObjectiveAndTaskCView(generics.CreateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        try:
            if not request.user.is_staff:
                info_logger.info(
                    f"Unauthorized full objective and task creation attempt by user {request.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'create',
                        'object_type': 'FullObjectiveAndTask',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff users can create objectives and tasks'},
                                status=status.HTTP_403_FORBIDDEN)

            auth_header = request.headers.get('Authorization')
            factory = APIRequestFactory()
            created_objectives = []
            updated_objectives = []
            created_tasks = []
            updated_tasks = []

            task_views = {
                'normal': (CreateNormalTaskView.as_view(), UpdateNormalTaskView.as_view()),
                'punctual': (CreatePunctualTaskView.as_view(), UpdatePunctualTaskView.as_view()),
                'event': (CreateEventView.as_view(), UpdateEventView.as_view())
            }

            # Process objectives and their tasks
            for objective_data in request.data.get('objectives', []):
                tasks_data = objective_data.pop('tasks', [])
                objective_id = objective_data.pop('objective_id', None)

                if objective_id:
                    # Update existing objective
                    objective_request = factory.put(request.path, objective_data, format='json')
                    objective_request.user = request.user
                    if auth_header:
                        objective_request.META['HTTP_AUTHORIZATION'] = auth_header
                    response = UpdateObjectiveView.as_view()(objective_request, pk=objective_id)
                else:
                    # Create new objective
                    objective_request = factory.post(request.path, objective_data, format='json')
                    objective_request.user = request.user
                    if auth_header:
                        objective_request.META['HTTP_AUTHORIZATION'] = auth_header
                    response = CreateObjectiveView.as_view()(objective_request)

                if response.status_code not in [status.HTTP_200_OK, status.HTTP_201_CREATED]:
                    raise Exception(getattr(response, 'data', {}))

                objective = getattr(response, 'data', {})
                objective_id = objective.get('id')

                # Strip nested tasks to avoid duplication in final output
                if 'tasks' in objective:
                    del objective['tasks']

                if response.status_code is status.HTTP_201_CREATED:
                    created_objectives.append(objective)
                else:
                    updated_objectives.append(objective)

                # Create/Update tasks for the objective
                for task_data in tasks_data:
                    task_type = task_data.pop('task_type', None)
                    task_id = task_data.pop('task_id', None)
                    if task_type in task_views:
                        if task_id:
                            # UPDATE task (do not modify the 'objective' field)
                            task_view = task_views[task_type][1]
                            task_request = factory.put(request.path, task_data, format='json')
                            task_request.parser_context = {'kwargs': {'pk': task_id}}
                            task_view.kwargs = {'pk': task_id}
                            task_request.user = request.user
                            if auth_header:
                                task_request.META['HTTP_AUTHORIZATION'] = auth_header
                            response = task_view(task_request, pk=task_id)
                        else:
                            # CREATE task (assign objective)
                            task_data['objective'] = objective_id
                            task_view = task_views[task_type][0]
                            task_request = factory.post(request.path, task_data, format='json')
                            task_request.user = request.user
                            if auth_header:
                                task_request.META['HTTP_AUTHORIZATION'] = auth_header
                            response = task_view(task_request)

                        if response.status_code not in [status.HTTP_200_OK, status.HTTP_201_CREATED]:
                            return Response(getattr(response, 'data', {}), status=response.status_code)

                        task = getattr(response, 'data', {})
                        if response.status_code == status.HTTP_201_CREATED:
                            created_tasks.append(task)
                        else:
                            updated_tasks.append(task)

            # Process standalone tasks that are not linked to any objective
            for task_data in request.data.get('tasks', []):
                task_type = task_data.pop('task_type', None)
                task_id = task_data.pop('task_id', None)
                if task_type in task_views:
                    task_view = task_views[task_type][1] if task_id else task_views[task_type][0]
                    task_request = factory.put(request.path, task_data, format='json') if task_id else (
                                   factory.post(request.path, task_data, format='json'))
                    task_request.parser_context = {'kwargs': {'pk': task_id}}
                    task_view.kwargs = {'pk': task_id}
                    task_request.user = request.user
                    if auth_header:
                        task_request.META['HTTP_AUTHORIZATION'] = auth_header
                    response = task_view(task_request, pk=task_id) if task_id else task_view(task_request)
                    if response.status_code not in [status.HTTP_200_OK, status.HTTP_201_CREATED]:
                        raise Exception(getattr(response, 'data', {}))
                    task = getattr(response, 'data', {})
                    if response.status_code is status.HTTP_201_CREATED:
                        created_tasks.append(task)
                    else:
                        updated_tasks.append(task)

            return Response({
                'created_objectives': created_objectives,
                'updated_objectives': updated_objectives,
                'created_tasks': created_tasks,
                'updated_tasks': updated_tasks
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            error_logger.error(
                f"Error creating objectives and tasks: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'FullObjectiveAndTask',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
