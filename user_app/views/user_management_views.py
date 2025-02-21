import traceback

from rest_framework import generics
from rest_framework import status
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from user_app.models import *
from user_app.serializers import *
from user_app.utils import *

class ListUsersProfileView(RetrieveUpdateAPIView):
    queryset = UserProfile.objects.all()
    lookup_field = None
    serializer_class = UserProfileSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        # Obtain the authenticated user
        user = self.request.user

        # Retrieve all user profiles
        profiles = UserProfile.objects.all()

        # Check if the authenticated user has permission to view all profiles
        if not user.is_staff and not user.is_superuser:
            # If not, filter the profiles to only include those owned by the user
            profiles = profiles.filter(user=user)

        return profiles

    def retrieve(self, request, *args, **kwargs):
        try:
            profiles = self.get_object()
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

    def get_object(self):
        # Obtain the authenticated user
        user = self.request.user

        # Retrieve all users
        users = User.objects.all()

        # Check if the authenticated user has permission to view all profiles
        if not user.is_staff and not user.is_superuser:
            # If not, filter the users to only include those owned by the user
            users = users.filter(profile__user=user)

        return users

    def retrieve(self, request, *args, **kwargs):
        try:
            users = self.get_object()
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