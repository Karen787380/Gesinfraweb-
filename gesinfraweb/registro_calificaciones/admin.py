from django.contrib import admin
from .models import Estudiante, Profesor, Curso, Calificacion

@admin.register(Estudiante)
class EstudianteAdmin(admin.ModelAdmin):
    list_display = ['codigo_estudiante', 'usuario', 'cedula', 'telefono']
    search_fields = ['codigo_estudiante', 'usuario__first_name', 'usuario__last_name', 'cedula']

@admin.register(Profesor)
class ProfesorAdmin(admin.ModelAdmin):
    list_display = ['codigo_profesor', 'usuario', 'especialidad']
    search_fields = ['codigo_profesor', 'usuario__first_name', 'usuario__last_name']

@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ['codigo_curso', 'nombre', 'creditos', 'semestre', 'profesor']
    list_filter = ['semestre', 'creditos']
    search_fields = ['codigo_curso', 'nombre']

@admin.register(Calificacion)
class CalificacionAdmin(admin.ModelAdmin):
    list_display = ['estudiante', 'curso', 'nota', 'periodo_academico', 'fecha_registro']
    list_filter = ['periodo_academico', 'curso']
    search_fields = ['estudiante__usuario__first_name', 'estudiante__usuario__last_name', 'curso__nombre']