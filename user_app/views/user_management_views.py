import traceback

from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from rest_framework import generics
from rest_framework import status
from django.core.exceptions import ObjectDoesNotExist
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from user_app.serializers import *
from user_app.utils import *

class ListUsersProfileView(RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        """Filter profile based on staff status"""
        user = self.request.user
        if not user.is_staff and not user.is_superuser:
            return get_object_or_404(UserProfile, user=user)
        return UserProfile.objects.all()

    def get_object(self):
        """Determine which user profile to retrieve based on staff status and request body."""
        request_user = self.request.user
        user_id = getattr(self.request, 'data', {}).get('user_id') if self.request.method in ['PATCH', 'PUT'] else None

        if request_user.is_staff or request_user.is_superuser:
            if user_id:
                target_user = get_object_or_404(User, id=user_id)

                # Prevent staff users from modifying another staff/admin profiles
                if target_user.is_staff and not request_user.is_superuser:
                    error_message = "You do not have permission to modify another staff user's profile."

                    # Log the unauthorized attempt
                    error_logger.error(
                        f"Unauthorized modification attempt: User {request_user.id} tried to modify staff user {target_user.id}'s profile.",
                        extra={
                            'user': request_user,
                            'action': 'update',
                            'object_type': 'UserProfile',
                            'view_name': self.__class__.__name__,
                            'target_user': target_user.id,
                        }
                    )
                    return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

                user = target_user
            else:
                user = request_user
        else:
            user = request_user  # Normal users can only access their own profile

        return get_object_or_404(UserProfile, user=user)  # Ensure a profile exists

    @extend_schema(
        summary="Retrieve user profiles",
        description=(
                "Permite a usuarios autenticados recuperar perfiles. "
                "Usuarios normales solo pueden recuperar su perfil. "
                "Staff/superusers pueden especificar user_id y tipo para filtrar resultados.\n\n"
                "**Filtros:**\n"
                "- user_id: ID del usuario\n"
                "- tipo: 0 o 1"
        ),
        parameters=[
            OpenApiParameter(
                name='user_id',
                required=False,
                type=int,
                location='query', # OpenApiParameter.QUERY replaced for warning
                description="Filtra por el ID del usuario"
            ),
            OpenApiParameter(
                name='tipo',
                required=False,
                type=int,
                location='query', # OpenApiParameter.QUERY replaced for warning
                description="Filtra por tipo (0 o 1)"
            ),
        ],
        responses={
            200: OpenApiResponse(
                description="Lista de perfiles de usuario",
                response=UserProfileSerializer(many=True)
            ),
            400: OpenApiResponse(
                description="Error en la consulta o servidor",
                response=SimpleErrorSerializer
            ),
            403: OpenApiResponse(
                description="Error de permisos",
                response=SimpleErrorSerializer
            ),
        }
    )
    def retrieve(self, request, *args, **kwargs):
        try:
            profiles = self.get_queryset()

            user_id = request.query_params.get('user_id', None)
            tipo = request.query_params.get('tipo', None)

            if user_id is not None:
                profiles = profiles.filter(user__id=user_id)

            if tipo is not None:
                tipo = int(tipo) if int(tipo) in [0, 1] else None
                profiles = profiles.filter(tipo=tipo)

            if profiles.count() < 1:
                error_logger.error(
                    f"User not found.",
                    extra={
                        'user': request.user,
                        'action': 'retrieve',
                        'object_type': 'UserProfile',
                        'view_name': self.__class__.__name__,
                        'stack_trace': traceback.format_exc(),  # Include stack trace for debugging
                    }
                )
                return Response({'error': "User not found."}, status=status.HTTP_404_NOT_FOUND)

            serializer = UserProfileSerializer(profiles, many=(request.user.is_staff and user_id is None))

            # Log successful profile retrieval
            info_logger.info(
                f"User profile retrieved successfully by user {request.user.id}",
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
                f"Error retrieving user profile: {str(e)}",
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
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        """Filter users based on staff status"""
        user = self.request.user

        if not user.is_staff and not user.is_superuser:
            return User.objects.filter(userprofile__user=user)

        return User.objects.all()

    def get_object(self):
        """Determine which user to retrieve/update based on staff status and request body"""
        request_user = self.request.user
        user_id = getattr(self.request, 'data', {}).get('user_id') if self.request.method in ['PATCH', 'PUT'] else None

        if request_user.is_staff or request_user.is_superuser:
            # If user_id is provided, retrieve that user; otherwise, use request_user
            if user_id:
                target_user = get_object_or_404(User, id=user_id)

                # Ensure only an admin can modify another staff user
                if target_user.is_staff and not request_user.is_superuser:
                    error_message = "You do not have permission to modify another staff user."

                    # Log the authorization failure
                    error_logger.error(
                        f"Unauthorized modification attempt: User {request_user.id} tried to modify staff user \
                        {target_user.id}",
                        extra={
                            'user': request_user,
                            'action': 'update',
                            'object_type': 'User',
                            'view_name': self.__class__.__name__,
                            'stack_trace': traceback.format_exc(),
                        }
                    )
                    return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)
                return target_user
        # Normal users can only access their own profile
        return request_user

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='user_id',
                description='Filter by user ID',
                required=False,
                type=int,
                location='query'  # OpenApiParameter.QUERY to avoid the warning
            ),
            OpenApiParameter(
                name='tipo',
                description='Filter by profile tipo (0 or 1)',
                required=False,
                type=int,
                location='query'  # OpenApiParameter.QUERY to avoid the warning
            ),
        ],
        responses={
            200: OpenApiResponse(
                description="List of users with profiles",
                response=UserSerializer(many=True)  # or whichever serializer is used
            ),
            400: OpenApiResponse(
                description="Bad request due to invalid parameters or internal error",
                response=OpenApiTypes.OBJECT  # generic JSON object
            ),
            403: OpenApiResponse(
                description="Forbidden: you do not have permission to perform this action",
                response=OpenApiTypes.OBJECT
            ),
        }
    )
    def retrieve(self, request, *args, **kwargs):
        """Retrieve user profiles based on permission level"""
        try:
            users = self.get_queryset()

            user_id = request.query_params.get('user_id', None)
            tipo = request.query_params.get('tipo', None)
            include_overseer_name = request.query_params.get('include_overseer_name', 'false').lower() == 'true'
            mine_only = request.query_params.get('mine_only', 'false').lower() == 'true'

            if mine_only is True:
                users = users.filter(id=request.user.id)

            if user_id is not None and mine_only is False:
                users = users.filter(id=user_id)

            if tipo is not None:
                tipo = int(tipo) if int(tipo) in [0, 1] else None
                users = users.filter(userprofile__tipo=tipo)

            serializer = self.get_serializer(users, many=True)
            data = serializer.data

            if include_overseer_name and include_overseer_name is True:
                for user in data:
                    profile = user.get('profile', {})
                    overseers = profile.get('overseers', [])

                    if overseers:
                        # Fetch all overseer users in one query (efficient)
                        overseer_users = User.objects.filter(id__in=overseers).select_related('userprofile')

                        overseer_map = {
                            o.id: f"{o.id} - {o.userprofile.nombre or ''} {o.userprofile.apellidos or ''}".strip()
                            for o in overseer_users
                        }

                        # Replace IDs with formatted strings
                        profile['overseers'] = [
                            overseer_map.get(o_id, str(o_id)) for o_id in overseers
                        ]

            # Log successful retrieval
            info_logger.info(
                f"User profile retrieved successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'retrieve',
                    'object_type': 'User',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(data)

        except TypeError as e:
            error_message = f"tipo value is not filled"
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
            error_message = f"tipo is not an interger"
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
            # Log error on failure
            error_logger.error(
                f"Error retrieving user profile: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'retrieve',
                    'object_type': 'User',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class DeleteUserView(generics.DestroyAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = User.objects.all()

    @extend_schema(
        responses={
            204: OpenApiResponse(description="User deleted successfully (no content)"),
            400: OpenApiResponse(
                description="Bad request or self-deletion attempt",
                response=OpenApiTypes.OBJECT
            ),
            403: OpenApiResponse(
                description="Forbidden: insufficient permissions to delete this user",
                response=OpenApiTypes.OBJECT
            ),
        }
    )
    def destroy(self, request, *args, **kwargs):
        try:
            user_to_delete = self.get_object()

            if user_to_delete == request.user:
                error_logger.error(
                    f"User {request.user.id} attempted to delete themselves.",
                    extra={
                        'user': request.user,
                        'action': 'delete_attempt',
                        'object_type': 'User',
                        'object_id': user_to_delete.id,
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'You cannot delete your own account.'},
                                status=status.HTTP_400_BAD_REQUEST)

            if request.user.is_superuser:
                pass  # Admin can delete any user (except themselves — already handled)

            elif request.user.is_staff:
                if user_to_delete.is_staff or user_to_delete.is_superuser:
                    error_logger.error(
                        f"Staff user {request.user.id} attempted to delete user {user_to_delete.id} \
                        with elevated privileges.",
                        extra={
                            'user': request.user,
                            'action': 'delete_attempt',
                            'object_type': 'User',
                            'object_id': user_to_delete.id,
                            'view_name': self.__class__.__name__,
                        }
                    )
                    return Response({'error': 'Staff users cannot delete other staff or admin users.'},
                                    status=status.HTTP_403_FORBIDDEN)

            else:
                error_logger.error(
                    f"Unauthorized deletion attempt by normal user {request.user.id} on user {user_to_delete.id}.",
                    extra={
                        'user': request.user,
                        'action': 'delete_attempt',
                        'object_type': 'User',
                        'object_id': user_to_delete.id,
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response({'error': 'Only staff or admin users can delete accounts.'},
                                status=status.HTTP_403_FORBIDDEN)

            response = super().destroy(request, *args, **kwargs)

            info_logger.info(
                f"User with id {kwargs['pk']} deleted by admin user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_type': 'User',
                    'object_id': kwargs['pk'],
                    'view_name': self.__class__.__name__,
                }
            )
            return response

        except Exception as e:
            error_logger.error(
                f"Error deleting user with id {kwargs['pk']}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_type': 'User',
                    'object_id': kwargs['pk'],
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class UpdateUserProfileView(generics.UpdateAPIView):
    """Allows staff users to update normal user profiles & admin users to update all profiles."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer

    def get_object(self):
        """Retrieve the UserProfile based on user_id while enforcing permissions."""
        request_user = self.request.user
        user_id = self.kwargs.get("user_id")  # Extract user_id from URL

        if not user_id:
            error_logger.error(
                f"Missing user_id: User {request_user.id} attempted to update a profile without specifying user_id.",
                extra={
                    'user': request_user,
                    'action': 'update',
                    'object_type': 'UserProfile',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            raise ValidationError({"error": "User ID is required."})

        # Retrieve the target UserProfile
        target_profile = get_object_or_404(UserProfile, user_id=user_id)
        target_user = target_profile.user  # Related User instance

        # Ensure only staff or admin users can update profiles
        if not request_user.is_staff and str(user_id) != str(request_user.id):
            error_logger.error(
                f"Unauthorized attempt: Normal user {request_user.id} tried to modify a profile.",
                extra={
                    'user': request_user,
                    'action': 'update',
                    'object_type': 'UserProfile',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            raise PermissionDenied("Only staff or admin users can update profiles.")

        # Staff users can only update normal users' profiles
        if request_user.is_staff and not request_user.is_superuser and str(user_id) != str(request_user.id):
            if target_user.is_staff:
                error_logger.error(
                    f"Unauthorized attempt: Staff user {request_user.id} tried to modify another staff profile.",
                    extra={
                        'user': request_user,
                        'action': 'update',
                        'object_type': 'UserProfile',
                        'view_name': self.__class__.__name__,
                        'stack_trace': traceback.format_exc(),
                    }
                )
                raise PermissionDenied("You do not have permission to modify another staff user.")

        return target_profile  # Return UserProfile instance

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="user_id",
                location="path",
                description="ID of the user whose profile will be updated",
                required=True,
                type=OpenApiTypes.INT
            ),
        ],
        request=UserProfileSerializer,
        responses={
            200: OpenApiResponse(
                description="User profile updated successfully",
                response=UserProfileSerializer
            ),
            400: OpenApiResponse(
                description="Validation error in profile update",
                response=OpenApiTypes.OBJECT
            ),
            403: OpenApiResponse(
                description="Forbidden: insufficient permissions",
                response=OpenApiTypes.OBJECT
            ),
            500: OpenApiResponse(
                description="Internal server error",
                response=OpenApiTypes.OBJECT
            ),
        }
    )
    def update(self, request, *args, **kwargs):
        """Handles updating the user profile while logging success and failures."""
        try:
            target_profile = self.get_object()
            profile_data = request.data.get("profile", {})
            serializer = self.get_serializer(target_profile, data=profile_data, partial=True)

            if serializer.is_valid():
                serializer.save()

                info_logger.info(
                    f"UserProfile updated successfully by user {request.user.id}, Target User ID: {target_profile.user.id}",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_type': 'UserProfile',
                        'object_id': target_profile.user.id,
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(serializer.data, status=status.HTTP_200_OK)

            error_logger.error(
                f"UserProfile update failed: Validation error for user {request.user.id}, Target User ID: {target_profile.user.id}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_type': 'UserProfile',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            error_logger.error(
                f"Error updating UserProfile: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_type': 'UserProfile',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AssignOverseerView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'normal_user_id': {'type': 'integer',
                                       'description': 'ID of the normal user to assign overseer to.'},
                    'staff_user_id': {'type': 'integer',
                                      'description': 'ID of the staff user (tutor) to be assigned as overseer.'}
                },
                'required': ['normal_user_id', 'staff_user_id']
            }
        },
        responses={
            201: OpenApiResponse(
                description="Overseer assigned successfully.",
                response=OverseerSerializer
            ),
            400: OpenApiResponse(
                description="Bad request. Validation error or relationship already exists.",
                response=OpenApiTypes.OBJECT
            ),
            403: OpenApiResponse(
                description="Forbidden. User does not have permission to assign overseers.",
                response=OpenApiTypes.OBJECT
            ),
            404: OpenApiResponse(
                description="One or both users not found.",
                response=OpenApiTypes.OBJECT
            )
        }
    )
    def post(self, request, *args, **kwargs):
        if not (request.user.is_staff or request.user.is_superuser):
            error_logger.error(
                f"Permission denied: User {request.user.id} attempted to assign overseer",
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer'
                }
            )
            return Response({'detail': 'You do not have permission to perform this action.'},
                            status=status.HTTP_403_FORBIDDEN)

        normal_user_id = request.data.get('normal_user_id')
        staff_user_id = request.data.get('staff_user_id')

        if not normal_user_id or not staff_user_id:
            error_logger.error(
                'Missing required parameters for assigning overseer',
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer',
                    'object_id': staff_user_id
                }
            )
            return Response({'detail': 'Both normal_user_id and staff_user_id are required.'},
                            status=status.HTTP_400_BAD_REQUEST)

        if normal_user_id == staff_user_id:
            error_logger.error(
                f'Invalid overseer assignment: User {normal_user_id} cannot oversee themselves',
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer',
                    'object_id': staff_user_id
                }
            )
            return Response({'detail': 'normal_user_id and staff_user_id cannot be the same.'},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            normal_user = UserProfile.objects.get(id=normal_user_id)
            staff_user = UserProfile.objects.get(id=staff_user_id)
        except ObjectDoesNotExist as e:
            missing_user_id = normal_user_id if 'normal_user_id' in str(e) else staff_user_id
            error_logger.error(
                f'UserProfile with ID {missing_user_id} does not exist',
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer',
                    'object_id': staff_user_id
                }
            )
            return Response({'detail': 'One or both users do not exist.'},
                            status=status.HTTP_404_NOT_FOUND)

        if normal_user.user.is_staff or normal_user.tipo == UserProfile.Tipo.TUTOR:
            error_logger.error(
                f'Invalid overseer assignment: User {normal_user_id} is a staff user or tutor',
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer',
                    'object_id': staff_user_id
                }
            )
            return Response({'detail': 'normal_user must not be a staff user or a tutor.'},
                            status=status.HTTP_400_BAD_REQUEST)

        if not staff_user.user.is_staff or staff_user.tipo != UserProfile.Tipo.TUTOR:
            error_logger.error(
                f'Invalid overseer assignment: User {staff_user_id} is not a staff user and tutor',
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer',
                    'object_id': staff_user_id
                }
            )
            return Response({'detail': 'staff_user must be a staff user and a tutor.'},
                            status=status.HTTP_400_BAD_REQUEST)

        overseer, created = Overseer.objects.get_or_create(normal_user=normal_user, staff_user=staff_user)

        if created:
            info_logger.info(
                f'Overseer assigned successfully: {staff_user_id} -> {normal_user_id} by User {request.user.id}',
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer',
                    'object_id': staff_user_id
                }
            )
            return Response(OverseerSerializer(overseer).data, status=status.HTTP_201_CREATED)

        error_logger.error(
            f'Overseer relationship already exists: {staff_user_id} -> {normal_user_id}',
            extra={
                'user': request.user,
                'action': 'assign_overseer',
                'view_name': self.__class__.__name__,
                'object_type': 'Overseer',
                'object_id': staff_user_id
            }
        )
        return Response({'detail': 'This overseer relationship already exists.'},
                        status=status.HTTP_400_BAD_REQUEST)


class UnassignOverseerView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'normal_user_id': {'type': 'integer',
                                       'description': 'ID of the normal user whose overseer will be unassigned.'},
                    'staff_user_id': {'type': 'integer', 'description': 'ID of the staff user (tutor) to unassign.'}
                },
                'required': ['normal_user_id', 'staff_user_id']
            }
        },
        responses={
            204: OpenApiResponse(
                description="Overseer relationship successfully unassigned.",
                response=None
            ),
            400: OpenApiResponse(
                description="Bad request. Validation error (e.g., missing fields, same user IDs).",
                response=OpenApiTypes.OBJECT
            ),
            403: OpenApiResponse(
                description="Forbidden. User does not have permission to unassign overseers.",
                response=OpenApiTypes.OBJECT
            ),
            404: OpenApiResponse(
                description="User(s) or overseer relationship not found.",
                response=OpenApiTypes.OBJECT
            )
        }
    )
    def delete(self, request, *args, **kwargs):
        if not (request.user.is_staff or request.user.is_superuser):
            error_logger.error(
                f"Permission denied: User {request.user.id} attempted to unassign overseer",
                extra={
                    'user': request.user,
                    'action': 'unassign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer'
                }
            )
            return Response({'detail': 'You do not have permission to perform this action.'},
                            status=status.HTTP_403_FORBIDDEN)

        normal_user_id = request.data.get('normal_user_id')
        staff_user_id = request.data.get('staff_user_id')

        if not normal_user_id or not staff_user_id:
            error_logger.error(
                'Missing required parameters for unassigning overseer',
                extra={
                    'user': request.user,
                    'action': 'unassign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer',
                    'object_id': staff_user_id
                }
            )
            return Response({'detail': 'Both normal_user_id and staff_user_id are required.'},
                            status=status.HTTP_400_BAD_REQUEST)

        if normal_user_id == staff_user_id:
            error_logger.error(
                f'Invalid unassign operation: User {normal_user_id} cannot oversee themselves',
                extra={
                    'user': request.user,
                    'action': 'unassign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer',
                    'object_id': staff_user_id
                }
            )
            return Response({'detail': 'normal_user_id and staff_user_id cannot be the same.'},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            normal_user = UserProfile.objects.get(id=normal_user_id)
            staff_user = UserProfile.objects.get(id=staff_user_id)
        except ObjectDoesNotExist as e:
            missing_user_id = normal_user_id if 'normal_user_id' in str(e) else staff_user_id
            error_logger.error(
                f'UserProfile with ID {missing_user_id} does not exist',
                extra={
                    'user': request.user,
                    'action': 'unassign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer',
                    'object_id': staff_user_id
                }
            )
            return Response({'detail': 'One or both users do not exist.'},
                            status=status.HTTP_404_NOT_FOUND)

        try:
            overseer_relationship = Overseer.objects.get(normal_user=normal_user, staff_user=staff_user)
        except ObjectDoesNotExist:
            error_logger.error(
                f'Overseer relationship does not exist: {staff_user_id} -> {normal_user_id}',
                extra={
                    'user': request.user,
                    'action': 'unassign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'Overseer',
                    'object_id': staff_user_id
                }
            )
            return Response({'detail': 'Overseer relationship does not exist.'},
                            status=status.HTTP_404_NOT_FOUND)

        overseer_relationship.delete()

        info_logger.info(
            f'Overseer successfully unassigned: {staff_user_id} -> {normal_user_id} by User {request.user.id}',
            extra={
                'user': request.user,
                'action': 'unassign_overseer',
                'view_name': self.__class__.__name__,
                'object_type': 'Overseer',
                'object_id': staff_user_id
            }
        )
        return Response({'detail': 'Overseer relationship successfully unassigned.'},
                        status=status.HTTP_204_NO_CONTENT)


class AmIAdminView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={
            200: OpenApiResponse(
                description="User is a superuser.",
                response=OpenApiTypes.OBJECT
            ),
            403: OpenApiResponse(
                description="User is not a superuser.",
                response=OpenApiTypes.OBJECT
            ),
            404: OpenApiResponse(
                description="User not found or missing user ID.",
                response=OpenApiTypes.OBJECT
            )
        }
    )
    def get(self, request):
        user_id = getattr(request.user, 'id', None)

        if not user_id:
            error_logger.error(
                f'Request user ID not included.',
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'User',
                    'object_id': user_id
                }
            )
            return Response({'detail': 'Request user ID not included.'},
                            status=status.HTTP_404_NOT_FOUND)

        try:
            user = User.objects.get(id=user_id)

            if user.is_superuser:
                return Response({'detail': 'You are a superuser.'},
                                status=status.HTTP_200_OK)
            else:
                return Response({'detail': 'You are not a superuser.'},
                                status=status.HTTP_403_FORBIDDEN)

        except User.DoesNotExist as e:
            error_logger.error(
                f'User ID {str(user_id)} does not exist. Inner exception: {e}',
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'User',
                    'object_id': user_id
                }
            )
            return Response({'detail': 'User does not exist.'},
                            status=status.HTTP_404_NOT_FOUND)


class AmIStaffView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={
            200: OpenApiResponse(
                description="User is a superuser.",
                response=OpenApiTypes.OBJECT
            ),
            403: OpenApiResponse(
                description="User is not a superuser.",
                response=OpenApiTypes.OBJECT
            ),
            404: OpenApiResponse(
                description="User not found or missing user ID.",
                response=OpenApiTypes.OBJECT
            )
        }
    )
    def get(self, request):
        user_id = getattr(request.user, 'id', None)

        if not user_id:
            error_logger.error(
                f'Request user ID not included.',
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'User',
                    'object_id': user_id
                }
            )
            return Response({'detail': 'Request user ID not included.'},
                            status=status.HTTP_404_NOT_FOUND)

        try:
            user_profile = UserProfile.objects.get(id=user_id)

            if user_profile.tipo == 1:
                return Response({'detail': 'You are a staff user.'},
                                status=status.HTTP_200_OK)
            else:
                return Response({'detail': 'You are not a staff user.'},
                                status=status.HTTP_403_FORBIDDEN)

        except User.DoesNotExist as e:
            error_logger.error(
                f'User ID {str(user_id)} does not exist. Inner exception: {e}',
                extra={
                    'user': request.user,
                    'action': 'assign_overseer',
                    'view_name': self.__class__.__name__,
                    'object_type': 'User',
                    'object_id': user_id
                }
            )
            return Response({'detail': 'User does not exist.'},
                            status=status.HTTP_404_NOT_FOUND)