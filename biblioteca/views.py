from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Libro
from .serializers import LibroSerializer


# Create your views here.
@api_view(['POST', 'PUT'])
@permission_classes([IsAuthenticated])
def crear_libro(request): # data => request.data
    serializado = LibroSerializer(data=request.data) # Serializar = Convertir al lenguaje

    if serializado.is_valid(): # contrasta si los datos recibidos son consistentes con el modelo interno (Libro)
        serializado.save()
        return Response(serializado.data, status=status.HTTP_201_CREATED)

    return Response(serializado.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def listar_libros(request):
    serializador = LibroSerializer(Libro.objects.all(), many=True)

    return Response(serializador.data, status=status.HTTP_200_OK)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def modificar_libro(request, id):
    try:
        libro_obtenido = Libro.objects.get(id=id)
        # partial=True permite enviar solo los campos que se desean modificar (propio de PATCH)
        serializado = LibroSerializer(libro_obtenido, data=request.data, partial=True)

        if serializado.is_valid():
            serializado.save()
            return Response(serializado.data, status=status.HTTP_200_OK)

        # si los datos no son válidos, se informan los errores al cliente
        return Response(serializado.errors, status=status.HTTP_400_BAD_REQUEST)

    except Libro.DoesNotExist: # Except si es que libro no existe
        return Response(status=status.HTTP_404_NOT_FOUND)

    except:  # Excepción general
        return Response(status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def eliminar_libro(request, id):
    try:
        libro_obtenido = Libro.objects.get(id=id)
        libro_obtenido.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    except Libro.DoesNotExist:  # Excepción si es que libro no existe
        return Response(status=status.HTTP_404_NOT_FOUND)

    except: # Excepción general
        return Response(status=status.HTTP_400_BAD_REQUEST)






