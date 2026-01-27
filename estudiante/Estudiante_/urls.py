from django.urls import path
from . import views

app_name = 'Estudiante_'  # Esto crea el namespace

urlpatterns = [
    path('', views.inicio, name='inicio'),  # Esta debe existir
    path('crear/', views.estudiante_crear, name='estudiante_crear'),
    path('listar/', views.estudiante_listar, name='estudiante_listar'),
    path('editar/<int:id>/', views.estudiante_editar, name='estudiante_editar'),
    path('eliminar/<int:id>/', views.estudiante_eliminar, name='estudiante_eliminar'),
]