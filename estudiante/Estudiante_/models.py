from django.db import models

class Estudiante(models.Model):
    nombres = models.CharField(max_length=200)
    apellidos = models.CharField(max_length=200)
    fecha_nacimiento = models.DateField()
    
    def __str__(self):
        return f"{self.nombres} {self.apellidos}"