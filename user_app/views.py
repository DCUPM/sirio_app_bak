import os
from uuid import uuid4

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.storage import default_storage
from django.core.validators import FileExtensionValidator
from django.utils.log import logging
from rest_framework import exceptions
from rest_framework import status
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Task, Event
from .models import UserProfile
from .serializers import TaskSerializer, EventSerializer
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


class ListTasksView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.is_staff:
            # Staff users can see all tasks
            tasks = Task.objects.all()
        else:
            # Regular users can only see their own tasks
            tasks = Task.objects.filter(user=user)

        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data)


class CreateTaskView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user

        # Permission check based on user roles and assigned user (if provided)
        if not user.is_staff:
            return Response(
                {'error': 'Only staff users can create tasks for others'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Check if assigning to another user (data should have a 'user' field)
        assigned_user_id = request.data.get('user')

        if assigned_user_id:
            try:
                assigned_user = User.objects.get(pk=assigned_user_id)
            except User.DoesNotExist:
                return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
            # Permission checks for admins and staff assigning to others (already implemented)
        else:
            # No 'user' field provided, assign to the requesting user
            assigned_user = user

        # Data is valid, create the task
        serializer = TaskSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=assigned_user)
        return Response({'message': 'The task was created successfully!'}, status=status.HTTP_201_CREATED)


class UpdateTaskView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, task_pk):
        user = request.user
        try:
            task = Task.objects.get(pk=task_pk)
        except Task.DoesNotExist:
            return Response({'error': 'Task not found'}, status=status.HTTP_404_NOT_FOUND)

        # Permission check based on user roles and task ownership
        if not (user.is_staff or task.user == user):
            return Response(
                {'error': 'You are not authorized to update this task'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Check if updating assigned user (data should have a 'user' field)
        assigned_user_id = request.data.get('user')

        if assigned_user_id:
            try:
                assigned_user = User.objects.get(pk=assigned_user_id)
            except User.DoesNotExist:
                return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
            # Permission checks for admins and staff assigning to others (already implemented)
        else:
            # No 'user' field provided, assume no change in assigned user
            assigned_user = task.user  # Maintain existing assigned user

        # Data is valid, update the task
        serializer = TaskSerializer(task, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'message': 'The task was updated successfully!'}, status=status.HTTP_200_OK)


class DeleteTaskView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request, task_pk):
        user = request.user
        try:
            task = Task.objects.get(pk=task_pk)
        except Task.DoesNotExist:
            return Response({'error': 'Task not found'}, status=status.HTTP_404_NOT_FOUND)

        # Permission check based on user roles and task ownership
        if not (user.is_staff or task.user == user):
            return Response(
                {'error': 'You are not authorized to delete this task'},
                status=status.HTTP_403_FORBIDDEN
            )

        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ListEventsView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.is_staff:
            events = Event.objects.all()  # Show all events if user is staff
        else:
            events = Event.objects.filter(user__in=[user])  # Filter for assigned user or creator (non-staff)
        serializer = EventSerializer(events, many=True)
        return Response(serializer.data)


class CreateEventView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user

        # Permission check (staff can also assign a user)
        if not user.is_staff and request.data.get('user'):
            return Response(
                {'error': 'Only staff users can assign users during creation'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = EventSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'message': 'The event was created successfully!'}, status=status.HTTP_201_CREATED)


class AssignUserToEventView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, event_pk):
        user = request.user
        try:
            event = Event.objects.get(pk=event_pk)
        except Event.DoesNotExist:
            return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)

        # Permission check (staff only)
        if not user.is_staff:
            return Response(
                {'error': 'Only staff users can assign users to events'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Check user to assign and event limit
        assigned_user_id = request.data.get('user')
        if not assigned_user_id:
            return Response({'error': 'Missing user ID in request body'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            assigned_user = User.objects.get(pk=assigned_user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

        if event.user.count() >= event.limite_integrantes:
            return Response(
                {'error': 'Event has reached its participant limit'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Add user to event (assuming ManyToMany relationship)
        event.user.add(assigned_user)
        event.save()  # Might not be necessary, depends on ManyToMany implementation
        return Response({'message': 'User assigned to event successfully!'}, status=status.HTTP_200_OK)


class UnAssignUserFromEventView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request, event_pk):
        try:
            event = Event.objects.get(pk=event_pk)
        except Event.DoesNotExist:
            return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)

        # Determine user to unassign
        user_id_to_unassign = request.data.get('user', request.user.id)
        # Check for "user" in request body, otherwise use request.user

        # Permission check: staff can unassign any user, others can only unassign themselves
        if user_id_to_unassign != request.user.id and not request.user.is_staff:
            return Response(
                {'error': 'You do not have permission to unassign other users from events.'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            user_to_unassign = User.objects.get(pk=user_id_to_unassign)
            event.user.remove(user_to_unassign)  # Remove user from event
            event.save()
            return Response(
                {'message': f'User {user_to_unassign.username} unassigned from the event successfully!'},
                status=status.HTTP_204_NO_CONTENT
            )
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


class UpdateEventView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, event_pk):
        user = request.user
        try:
            event = Event.objects.get(pk=event_pk)
        except Event.DoesNotExist:
            return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)

        # Permission check (staff can update any event, user can only update own)
        if not (user.is_staff or event.user.filter(pk=user.pk).exists()):
            return Response(
                {'error': 'You are not authorized to update this event'},
                status=status.HTTP_403_FORBIDDEN)

        serializer = EventSerializer(event, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'message': 'The event was updated successfully!'}, status=status.HTTP_200_OK)


class DeleteEventView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request, event_pk):
        user = request.user
        try:
            event = Event.objects.get(pk=event_pk)
        except Event.DoesNotExist:
            return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)

        # Permission check (staff only)
        if not user.is_staff:
            return Response({'error': 'Only staff users can delete events'}, status=status.HTTP_403_FORBIDDEN)

        # Remove event from assigned users (assuming ManyToMany relationship)
        event.user.clear()  # Clears all assigned users

        event.delete()
        return Response({'message': 'Event deleted successfully!'}, status=status.HTTP_204_NO_CONTENT)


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
        image_filenames = default_storage.listdir(default_images_path)

        # Clean all filenames using list comprehension
        cleaned_filenames = [
            f'{name}'.strip("[']").strip(",")  # Remove single quotes, brackets, and commas
            for name in image_filenames if name  # Exclude empty URLs
        ]

        # Construct image URLs using MEDIA_URL
        image_urls = [
            f'{settings.MEDIA_URL}{default_images_path}{filename}'
            for filename in cleaned_filenames
        ]

        # Return response with cleaned URLs
        return Response({'images': image_urls})
