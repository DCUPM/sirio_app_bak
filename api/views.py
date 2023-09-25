from rest_framework import viewsets, permissions, status, mixins
from rest_framework.response import Response

from main.models import User
from .serializers import UserSerializer
from api.permissions import IsStaffUser


class UserViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """
    queryset = User.objects.all().order_by('-timestamp')
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, ]

    def create(self, request):
        return Response(status=status.HTTP_401_UNAUTHORIZED)

    def get_queryset(self):
        """
        The get_queryset function is used to get the queryset of the user data corresponding to the logged-in user.
        It is called when the view is instantiated, and it returns a list containing this user only.
        """
        # after get all products on DB it will be filtered by its owner and return the queryset
        # owner_queryset = self.queryset.filter(username=self.request.user.username)  # Original
        owner_queryset = self.queryset.filter(email=self.request.user.email)  # Mod for CustomUser
        return owner_queryset  # Default


class StaffViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """
    queryset = User.objects.all().order_by('-timestamp')
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, IsStaffUser, ]

    # def get_queryset(self):
    #    not_admin_queryset = self.queryset.filter(admin=self.request.user.is_admin)


"""
class GroupViewSet(viewsets.ModelViewSet):
    """
"""API endpoint that allows groups to be viewed or edited."""
"""
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]
"""
