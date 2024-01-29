# from django.shortcuts import render
# from rest_framework import viewsets
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import UserProfile, Tasks
from django.contrib.auth.models import User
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
