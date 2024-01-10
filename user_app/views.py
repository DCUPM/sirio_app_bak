# from django.shortcuts import render
# from rest_framework import viewsets
# from rest_framework.generics import RetrieveUpdateAPIView, RetrieveAPIView
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated
# from .models import UserProfile
# from .serializers import UserProfileSerializer


# Create your views here.
# class ListUsersViewSet(RetrieveAPIView):
#     queryset = UserProfile.objects.all()
#     lookup_field = None
#     serializer_class = ProfileDetailsSerializer
#     permission_classes = (IsAuthenticated),
#
#     def get_object(self, request, pk=None):
#         # Obtenemos el usuario autenticado
#         user = request.user
#
#         # Filtramos los objetos Profile por el usuario autenticado
#         profile = UserProfile.objects.filter(user=user).first()
#
#         return profile
