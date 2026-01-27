from django.db import models
from django.contrib.auth.models import User

class RegistroCalificacion(models.Model):
    # Campos solicitados EXACTAMENTE como se piden
    Asignatura = models.CharField(
        max_length=100,
        verbose_name="Asignatura"
    )
    
    Nota_Obtenida = models.DecimalField(
        max_digits=5,
        decimal_places=2,  # Para notas como 18.50, 20.00
        verbose_name="Nota Obtenida"
    )
    
    Fecha_Evaluacion = models.DateField(
        verbose_name="Fecha de Evaluación"
    )
    
    Usuario_Registro = models.ForeignKey(
        User,
        on_delete=models.CASCADE,  # ← on_delete=models.CASCADE como se solicita
        verbose_name="Usuario que registra"
    )
    
    # Campo adicional para fecha de registro (sugerido, pero no requerido)
    fecha_registro = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de Registro"
    )
    
    class Meta:
        verbose_name = "Registro de Calificación"
        verbose_name_plural = "Registros de Calificaciones"
        ordering = ['-fecha_registro']
    
    def __str__(self):
        return f"{self.Asignatura} - {self.Nota_Obtenida}"