from django.db import models
from django.contrib.auth.models import User

class Equipo(models.Model):
    numero_inventario = models.CharField(
        max_length=100, 
        unique=True, 
        verbose_name="Número de inventario"
    )
    descripcion = models.CharField(
        max_length=255, 
        verbose_name="Descripción o nombre del equipo"
    )
    precio_adquisicion = models.DecimalField(
        max_digits=12, 
        decimal_places=2,
        verbose_name="Precio de adquisición"
    )
    usuario_responsable = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        verbose_name="Usuario responsable del registro"
    )
    fecha_registro = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de registro"
    )

    def __str__(self):
        return f"{self.numero_inventario} - {self.descripcion}"

    class Meta:
        verbose_name = "Equipo"
        verbose_name_plural = "Equipos"
        ordering = ['-fecha_registro']