import traceback

from rest_framework import generics
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from user_app.serializers import *
from user_app.models import *
from user_app.utils import *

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

from dj_rest_auth.registration.views import RegisterView
from user_app.views.user_management_views import ListUsersAndProfileView, AssignOverseerView
from user_app.views.objective_management_views import AssignObjectiveCView
from user_app.views.task_management_views import AssignTaskView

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

        for user_data in users_data:
            username = user_data.get("username")
            email = user_data.get("email")
            pwd1 = user_data.get("password1")
            pwd2 = user_data.get("password2")

            if not username or not email:
                errors.append({'error': 'Username and email are required', 'data': user_data})
                continue

            # Prepare user registration data
            user_profile_data = {
                "username": username,
                "email": email,
                "password1": pwd1,
                "password2": pwd2
            }

            # Attempt to register user
            try:
                User.objects.get(Q(username=username) | Q(email=email))
                is_new_user = False
            except User.DoesNotExist:
                register_request = factory.post(
                    'auth/registration/', user_profile_data, format='json'
                )
                register_request.user = request.user
                if auth_header:
                    register_request.META['HTTP_AUTHORIZATION'] = auth_header

                register_view = RegisterView.as_view()
                response = register_view(register_request)

                if response.status_code not in [200, 201]:
                    errors.append({'error': str(getattr(response, 'data', '')), 'data': user_data})
                    continue  # Skip profile update if registration fails

                is_new_user = True

            # Patch profile data
            profile_patch_data = {
                "email": email,
                "first_name": user_data.get("first_name", ""),
                "last_name": user_data.get("last_name", ""),
                "profile": user_data.get("profile", {})
            }

            update_request = factory.patch(
                'auth/user/', profile_patch_data, format='json'
            )
            update_request.user = request.user
            if auth_header:
                update_request.META['HTTP_AUTHORIZATION'] = auth_header

            update_view = ListUsersAndProfileView.as_view()
            response = update_view(update_request)

            if response.status_code not in [200, 201]:
                errors.append({'error': str(getattr(response, 'data', '')), 'data': user_data})
                continue  # Skip assignments if profile update fails

            user_id = getattr(response, 'data', None).get('pk')
            created_users.append({'user_id': user_id, 'username': username, 'new': is_new_user})

            # Assign objectives
            for obj in user_data.get('objectives', []):
                obj_request = factory.post('assign-objective/', {
                    'objective_id': obj,
                    'user_id': user_id
                }, format='json')
                obj_request.user = request.user
                if auth_header:
                    obj_request.META['HTTP_AUTHORIZATION'] = auth_header

                obj_view = AssignObjectiveCView.as_view()
                obj_response = obj_view(obj_request)
                if obj_response.status_code != 200:
                    errors.append({'error': str(getattr(obj_response, 'data', '')), 'objective_id': obj})

            # Assign tasks
            for task in user_data.get('tasks', []):
                task_request = factory.post('assign-task/', {
                    'task_id': task,
                    'user_id': user_id
                }, format='json')
                task_request.user = request.user
                if auth_header:
                    task_request.META['HTTP_AUTHORIZATION'] = auth_header

                task_view = AssignTaskView.as_view()
                task_response = task_view(task_request)
                if task_response.status_code != 200:
                    errors.append({'error': str(getattr(task_response, 'data', '')), 'task_id': task})

        return Response({
            'created_users': created_users,
            'errors': errors
        }, status=status.HTTP_207_MULTI_STATUS)
