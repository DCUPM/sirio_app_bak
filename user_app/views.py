from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Profile
from .serializers import Profile, UserProfileDetailsSerializer


# Create your views here.
class ProfileViewset(viewsets.ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = UserProfileDetailsSerializer
    permission_classes = [IsAuthenticated]
