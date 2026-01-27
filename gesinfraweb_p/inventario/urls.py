from django.urls import path
from . import views

urlpatterns = [
    path('', views.listar_equipos, name='listar_equipos'),
    path('nuevo/', views.crear_equipo, name='crear_equipo'),
]