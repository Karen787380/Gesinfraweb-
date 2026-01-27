from django.db import models
from django.contrib.auth.models import User

class Estudiante(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    codigo_estudiante = models.CharField(max_length=20, unique=True)
    cedula = models.CharField(max_length=15, unique=True)
    telefono = models.CharField(max_length=15)
    fecha_nacimiento = models.DateField()
    direccion = models.TextField()
    
    def __str__(self):
        return f"{self.usuario.first_name} {self.usuario.last_name}"

class Profesor(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    codigo_profesor = models.CharField(max_length=20, unique=True)
    especialidad = models.CharField(max_length=100)
    telefono = models.CharField(max_length=15)
    
    def __str__(self):
        return f"Prof. {self.usuario.first_name} {self.usuario.last_name}"

class Curso(models.Model):
    codigo_curso = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=200)
    creditos = models.IntegerField()
    semestre = models.CharField(max_length=20)
    descripcion = models.TextField(blank=True)
    profesor = models.ForeignKey(Profesor, on_delete=models.SET_NULL, null=True)
    
    def __str__(self):
        return self.nombre

class Calificacion(models.Model):
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE)
    nota = models.DecimalField(max_digits=4, decimal_places=2)
    periodo_academico = models.IntegerField()
    fecha_registro = models.DateField(auto_now_add=True)
    observaciones = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['estudiante', 'curso', 'periodo_academico']
    
    def __str__(self):
        return f"{self.estudiante} - {self.curso}: {self.nota}"
