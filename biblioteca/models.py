from django.db import models

# Create your models here.
class Autor(models.Model):
    nombre = models.CharField(max_length=100, null=False)
    nacionalidad = models.CharField(max_length=50, null=False)
    anio_nacimiento = models.IntegerField(null=False)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name_plural = 'Autores'
        ordering = ['nombre']

class Libro(models.Model):
    titulo = models.CharField(max_length=200, null=False)
    isbn = models.CharField(max_length=20, null=False, unique=True)
    anio_publicacion = models.IntegerField(null=False)

    # relaciones
    autor = models.ForeignKey(Autor, on_delete=models.CASCADE, related_name='autor')

    def __str__(self):
        return self.titulo

    class Meta:
        verbose_name_plural = 'Libros'
        ordering = ['titulo']
