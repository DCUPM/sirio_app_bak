from rest_framework import viewsets, permissions, status
from rest_framework.response import Response

from main.models import User
from .serializers import UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """
    queryset = User.objects.all().order_by('-timestamp')
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, ]

    def create(self, request, *args, **kwargs):
        # Verificar el tipo de usuario autenticado
        if request.user.is_staff:
            # Verificar que no sea un usuario staff (el que se este creando) (a menos que sea el administrador)
            if not request.user.is_admin and request.data.get('is_staff'):
                return Response(status=status.HTTP_403_FORBIDDEN)
            # Crear un nuevo usuario
            serializer = UserSerializer(data=request.data, context={'request': request})
            # Pasa el contexto de la solicitud (linea anterior)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response(status=status.HTTP_403_FORBIDDEN)

    def get_queryset(self):
        # Verificar el tipo de usuario autenticado
        if self.request.user.is_admin:
            return User.objects.all()
        elif self.request.user.is_staff:
            return User.objects.filter(is_staff=True)
        else:
            return User.objects.filter(email=self.request.user.email)

    def update(self, request, *args, **kwargs):
        user = self.get_object()
        request_data = request.data.copy()  # Copia mutable de request.data

        # Verificar si el usuario autenticado es el propietario del objeto
        if request.user == user:
            # Este bloque maneja la actualización de la contraseña
            if 'password' in request_data:
                user.set_password(request_data['password'])
                request_data['password'] = user.password

            serializer = UserSerializer(user, data=request_data, partial=True, context={'request': request})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # El usuario no es el propietario, verificar si es un usuario staff o administrador
        if request.user.is_staff:
            # Verificar que no sea un usuario staff (el que se esté actualizando) a menos que sea administrador
            if not request.user.is_admin and user.is_staff:
                return Response(status=status.HTTP_403_FORBIDDEN)

            # Este bloque maneja la actualización de la contraseña
            if 'password' in request_data:
                user.set_password(request_data['password'])
                request_data['password'] = user.password

            serializer = UserSerializer(user, data=request_data, partial=True, context={'request': request})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response(status=status.HTTP_403_FORBIDDEN)

    def destroy(self, request, *args, **kwargs):
        # Verificar el tipo de usuario autenticado
        if request.user.is_admin:
            user = self.get_object()
            user.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        else:
            return Response(status=status.HTTP_403_FORBIDDEN)


"""
class GroupViewSet(viewsets.ModelViewSet):
    """
"""API endpoint that allows groups to be viewed or edited."""
"""
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]
"""
