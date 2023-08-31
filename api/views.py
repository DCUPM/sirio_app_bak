from rest_framework import viewsets, permissions
from main.models import User
from .serializers import UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """
    queryset = User.objects.all().order_by('-timestamp')
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]


"""
class GroupViewSet(viewsets.ModelViewSet):
    """
"""API endpoint that allows groups to be viewed or edited."""
"""
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]
"""