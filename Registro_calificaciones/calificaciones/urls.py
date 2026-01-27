from django.urls import path
from . import views

urlpatterns = [
    # Ruta para la página principal (inicio)
    path('', views.inicio, name='inicio'),
    
    # Ruta para listar calificaciones
    path('lista/', views.lista_calificaciones, name='lista_calificaciones'),
    
    # Ruta para crear nueva calificación
    path('crear/', views.crear_calificacion, name='crear_calificacion'),
]