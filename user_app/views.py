from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.storage import default_storage
from rest_framework import status
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Tasks
from .models import UserProfile
from .serializers import UserProfileSerializer, UserSerializer, TaskSerializer


# Create your views here.
class ListUsersProfile(RetrieveUpdateAPIView):
    queryset = UserProfile.objects.all()
    lookup_field = None
    serializer_class = UserProfileSerializer
    permission_classes = (IsAuthenticated, )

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


class RetrieveProfilePictureView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        user = request.user
        profile = user.userprofile

        # Ensure access is authorized
        if profile.profile_picture is None:
            return Response({'error': 'No profile picture uploaded'}, status=status.HTTP_404_NOT_FOUND)

        # Retrieve image data
        with profile.profile_picture.open(mode='rb') as f:
            image_data = f.read()

        # Return response with content type and optional headers
        response = Response(image_data, content_type='image/jpeg')
        response.headers['Content-Disposition'] = f'attachment; filename={profile.profile_picture.name}'
        return response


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
