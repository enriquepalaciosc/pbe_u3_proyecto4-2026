from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token # Corrección, no era tokenize

@api_view(['POST'])
@permission_classes([AllowAny]) # permito acceso a cualquiera (sin auth)
def login(request):
    # obtiene el username y password desde el json que envía frontend
    usuario = request.data.get('username')
    password = request.data.get('password')

    # validación muy simple para verificar que el nombre de usuario y contraseña no lleguen vacías
    if not usuario or not password:
        return Response(
            { 'error': 'Se requieren usuario y contraseña'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # intento de login
    user = authenticate(username=usuario, password=password)

    # Si el usuario no es correcto, la variable "user" quedará vacía
    if user is not None:
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'usuario': user.username,
            'user_id': user.id
        }, status=status.HTTP_200_OK)

    else:
        return Response(
            { 'error': 'Credenciales no válidas' },
            status=status.HTTP_401_UNAUTHORIZED
        )






@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    # Borrar el token y forzar cierre de sesión
    request.user.auth_token.delete()
    return Response({
        "message": "Usuario ha cerrado sesión correctamente"
    }, status=status.HTTP_202_ACCEPTED)
