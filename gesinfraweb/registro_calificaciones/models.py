from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator 
from django.utils import timezone

class Estudiante(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='estudiante')
    codigo_estudiante = models.CharField(max_length=20, unique=True)
    cedula = models.CharField(max_length=15, unique=True)
    telefono = models.CharField(max_length=15)
    direccion = models.TextField()
    año_lectivo = models.CharField(max_length=20, help_text="Ej: 2025-2026")
    
    def __str__(self):
        return f"{self.usuario.first_name} {self.usuario.last_name} ({self.codigo_estudiante})"

class Profesor(models.Model): 
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profesor')
    codigo_profesor = models.CharField(max_length=20, unique=True)
    especialidad = models.CharField(max_length=100)
    telefono = models.CharField(max_length=15)

    def __str__(self):
        return f"Prof. {self.usuario.first_name} {self.usuario.last_name}"

class Curso(models.Model):
    codigo_curso = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=200) # Ej: "Decimo EGB - A"
    creditos = models.IntegerField(default=1) 
    año_lectivo = models.CharField(max_length=20, help_text="Ej: 2025-2026")
    descripcion = models.TextField(blank=True)
    profesor = models.ForeignKey(Profesor, on_delete=models.SET_NULL, null=True, related_name='cursos')
    
    def __str__(self):
        return f"{self.nombre} - {self.año_lectivo}"

class Asignatura(models.Model):
    nombre = models.CharField(max_length=100) # Ej: "Matemáticas", "Lengua y Literatura"
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name='asignaturas')
    profesor = models.ForeignKey(Profesor, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        unique_together = ['nombre', 'curso'] 

    def __str__(self):
        return f"{self.nombre} ({self.curso.nombre})"

class Matricula(models.Model):
    ESTADOS = [
        ('activo', 'Activo'),
        ('inactivo', 'Inactivo'),
        ('graduado', 'Graduado'),
        ('retirado', 'Retirado')
    ]
    
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE, related_name='matriculas')
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name='matriculas')
    fecha_matricula = models.DateField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='activo')
    
    class Meta:
        unique_together = ['estudiante', 'curso']
        verbose_name = 'Matrícula'
        verbose_name_plural = 'Matrículas'
    
    def __str__(self):
        return f"{self.estudiante} en {self.curso}"

class Calificacion(models.Model):
    # Opciones para el tipo de evaluación
    TIPO_EVALUACION = [
        ('actividad', 'Actividad/Tarea (70%)'),
        ('proyecto', 'Proyecto Final (30%)'),
        ('examen', 'Examen Trimestral (30%)'),
    ]

    # --- NUEVO: Opciones de Trimestres ---
    TRIMESTRES = [
        ('T1', 'Trimestre 1'),
        ('T2', 'Trimestre 2'),
        ('T3', 'Trimestre 3'),
    ]

    matricula = models.ForeignKey(Matricula, on_delete=models.CASCADE, related_name='calificaciones')
    asignatura = models.ForeignKey(Asignatura, on_delete=models.CASCADE, related_name='calificaciones')
    profesor = models.ForeignKey(Profesor, on_delete=models.CASCADE)
    
    # --- NUEVO CAMPO: Nombre de la actividad ---
    nombre_actividad = models.CharField(max_length=150, blank=True, null=True, help_text="Ej: Lección pág. 40")

    tipo_evaluacion = models.CharField(max_length=50, choices=TIPO_EVALUACION)
    
    nota = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)]
    )
    
    # --- MODIFICADO: Ahora usa choices ---
    periodo_academico = models.CharField(max_length=20, choices=TRIMESTRES, default='T1')
    
    fecha_registro = models.DateField(auto_now_add=True)
    observaciones = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = 'Calificaciones'
    
    def __str__(self):
        return f"{self.asignatura.nombre}: {self.nota} ({self.matricula.estudiante.usuario.first_name})"
    
    def obtener_estudiante(self):
        return self.matricula.estudiante
    
    def obtener_curso(self):
        return self.matricula.curso

class ReporteCalificaciones(models.Model):
    titulo = models.CharField(max_length=200)
    tipo_reporte = models.CharField(max_length=50, choices=[
        ('curso', 'Por Curso'),
        ('estudiante', 'Por Estudiante'),
        ('periodo', 'Por Período Académico'),
        ('general', 'General')
    ])
    fecha_generacion = models.DateTimeField(auto_now_add=True)
    archivo = models.FileField(upload_to='reportes_calificaciones/', blank=True, null=True)
    parametros = models.JSONField(default=dict)
    generado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    def __str__(self):
        return f"{self.titulo} - {self.fecha_generacion.strftime('%Y-%m-%d')}"