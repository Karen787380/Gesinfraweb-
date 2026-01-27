# calificaciones/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import RegistroCalificacion
from .forms import RegistroCalificacionForm

def inicio(request):
    """Página principal"""
    total = RegistroCalificacion.objects.count()
    return render(request, 'calificaciones/inicio.html', {
        'total_calificaciones': total
    })

def lista_calificaciones(request):
    """Lista todas las calificaciones"""
    busqueda = request.GET.get('busqueda', '')
    
    # USO CORRECTO DEL ORM: Obtener todos los registros
    calificaciones = RegistroCalificacion.objects.all()
    
    # USO CORRECTO DEL ORM: Filtrar si hay búsqueda
    if busqueda:
        calificaciones = calificaciones.filter(Asignatura__icontains=busqueda)
    
    return render(request, 'calificaciones/listar.html', {
        'calificaciones': calificaciones,
        'busqueda': busqueda
    })

def crear_calificacion(request):
    """Crea una nueva calificación"""
    if request.method == 'POST':
        form = RegistroCalificacionForm(request.POST)
        if form.is_valid():
            # USO CORRECTO DEL ORM: Guardar en base de datos
            nueva_calificacion = form.save()
            messages.success(request, f'✅ Calificación para "{nueva_calificacion.Asignatura}" creada exitosamente!')
            return redirect('lista_calificaciones')
    else:
        form = RegistroCalificacionForm()
    
    return render(request, 'calificaciones/formulario.html', {'form': form})