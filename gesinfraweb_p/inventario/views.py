from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Equipo
from .forms import EquipoForm

@login_required
def listar_equipos(request):
    """Vista para listar todos los equipos"""
    equipos = Equipo.objects.all()
    return render(request, 'inventario/listar_equipos.html', {'equipos': equipos})

@login_required
def crear_equipo(request):
    """Vista para crear un nuevo equipo"""
    if request.method == 'POST':
        form = EquipoForm(request.POST)
        if form.is_valid():
            equipo = form.save(commit=False)
            equipo.usuario_responsable = request.user
            equipo.save()
            return redirect('listar_equipos')
    else:
        form = EquipoForm()
    
    return render(request, 'inventario/crear_equipo.html', {'form': form})