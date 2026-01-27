from django.contrib import admin
from .models import RegistroCalificacion

@admin.register(RegistroCalificacion)
class RegistroCalificacionAdmin(admin.ModelAdmin):
    # Usa los nombres CORRECTOS de los campos del modelo actualizado
    list_display = ('Asignatura', 'Nota_Obtenida', 'Usuario_Registro', 'Fecha_Evaluacion', 'fecha_registro')
    list_filter = ('Usuario_Registro', 'Fecha_Evaluacion')  # Filtros correctos
    search_fields = ('Asignatura', 'Usuario_Registro__username')
    ordering = ('-fecha_registro',)
    
    # Si quieres agrupar campos en el formulario de admin
    fieldsets = (
        ('Información de la Calificación', {
            'fields': ('Asignatura', 'Nota_Obtenida', 'Fecha_Evaluacion')
        }),
        ('Información del Usuario', {
            'fields': ('Usuario_Registro',)
        }),
    )