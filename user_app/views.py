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

from .models import Tasks
from .models import UserProfile
from .serializers import TaskSerializer
from .serializers import UserProfileSerializer, UserSerializer

# Configure logger
logger = logging.getLogger(__name__)


class ListUsersProfile(RetrieveUpdateAPIView):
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


class ListUsersAndProfile(RetrieveUpdateAPIView):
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


class ListTasks(RetrieveUpdateAPIView):
    queryset = Tasks.objects.all()
    lookup_field = None
    serializer_class = TaskSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self, request):
        # Obtain the authenticated user
        user = request.user

        # Retrieve all user profiles
        tasks = Tasks.objects.all()

        # Check if the authenticated user has permission to view all tasks
        if not user.is_staff and not user.is_superuser:
            # If not, filter the tasks to only include those owned by the user
            tasks = tasks.filter(user=user)

        return tasks

    def retrieve(self, request, pk=None):
        tasks = self.get_object(request)
        serializer = self.get_serializer(tasks, many=True)

        return Response(serializer.data)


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
