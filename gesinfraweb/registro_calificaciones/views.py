from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Count
from django.core.paginator import Paginator
from django.http import JsonResponse
import json
from datetime import datetime

# Importamos todos los modelos incluyendo Asignatura
from .models import Estudiante, Profesor, Curso, Calificacion, Matricula, ReporteCalificaciones, Asignatura
from .forms import (
    EstudianteForm, ProfesorForm, CursoForm, CalificacionForm, 
    MatriculaForm, ReporteCalificacionesForm, FiltroCalificacionesForm,
    BusquedaEstudianteForm, RegistroMultipleCalificacionesForm
)

# ============================================
# 1. GESTIÓN DE NOTAS (SÁBANA DE NOTAS Y BOLETA)
# ============================================

@login_required
def gestionar_notas_curso(request, curso_id):
    """
    Vista principal para ver las notas de un curso.
    El usuario debe seleccionar una ASIGNATURA para ver los promedios.
    """
    curso = get_object_or_404(Curso, pk=curso_id)
    asignaturas = curso.asignaturas.all()
    
    asignatura_id = request.GET.get('asignatura')
    asignatura_seleccionada = None
    tabla_calificaciones = []

    if asignatura_id:
        asignatura_seleccionada = get_object_or_404(Asignatura, pk=asignatura_id)
        matriculas = Matricula.objects.filter(curso=curso, estado='activo').select_related('estudiante', 'estudiante__usuario')

        for matricula in matriculas:
            # Filtramos notas SOLO de esta asignatura
            notas_base = Calificacion.objects.filter(matricula=matricula, asignatura=asignatura_seleccionada)

            # --- CÁLCULO DEL 70% (ACTIVIDADES) ---
            prom_actividades = notas_base.filter(tipo_evaluacion='actividad').aggregate(prom=Avg('nota'))['prom'] or 0
            ponderado_70 = float(prom_actividades) * 0.70
            
            # --- CÁLCULO DEL 30% (PROYECTO Y EXAMEN) ---
            nota_proy = notas_base.filter(tipo_evaluacion='proyecto').first()
            nota_exam = notas_base.filter(tipo_evaluacion='examen').first()
            
            val_proy = float(nota_proy.nota) if nota_proy else 0
            val_exam = float(nota_exam.nota) if nota_exam else 0
            
            if nota_proy or nota_exam:
                prom_evaluacion = (val_proy + val_exam) / 2
            else:
                prom_evaluacion = 0
                
            ponderado_30 = prom_evaluacion * 0.30
            
            # --- NOTA FINAL ---
            nota_final = ponderado_70 + ponderado_30
            
            tabla_calificaciones.append({
                'estudiante': matricula.estudiante,
                'matricula_id': matricula.id,
                'prom_actividades': round(prom_actividades, 2),
                'ponderado_70': round(ponderado_70, 2),
                'valor_proyecto': val_proy,
                'valor_examen': val_exam,
                'prom_evaluacion': round(prom_evaluacion, 2),
                'ponderado_30': round(ponderado_30, 2),
                'nota_final': round(nota_final, 2),
                'aprobado': nota_final >= 7
            })

    return render(request, 'registro_calificaciones/gestion_notas.html', {
        'curso': curso,
        'asignaturas': asignaturas,
        'asignatura_seleccionada': asignatura_seleccionada,
        'tabla_calificaciones': tabla_calificaciones
    })

@login_required
def imprimir_boleta(request, matricula_id):
    """
    Genera la boleta iterando por TODAS las asignaturas del curso.
    """
    matricula = get_object_or_404(Matricula, pk=matricula_id)
    curso = matricula.curso
    asignaturas = curso.asignaturas.all()
    
    boleta_items = []
    promedio_general_suma = 0
    total_materias = 0

    for asignatura in asignaturas:
        notas = Calificacion.objects.filter(matricula=matricula, asignatura=asignatura)
        
        # 70%
        prom_act = notas.filter(tipo_evaluacion='actividad').aggregate(prom=Avg('nota'))['prom'] or 0
        p70 = float(prom_act) * 0.70
        
        # 30%
        n_proy = notas.filter(tipo_evaluacion='proyecto').first()
        n_exam = notas.filter(tipo_evaluacion='examen').first()
        v_proy = float(n_proy.nota) if n_proy else 0
        v_exam = float(n_exam.nota) if n_exam else 0
        
        prom_eval = (v_proy + v_exam) / 2
        p30 = prom_eval * 0.30
        
        nota_final = p70 + p30
        
        if nota_final > 0 or prom_act > 0: # Solo mostramos materias con alguna actividad
            boleta_items.append({
                'asignatura': asignatura.nombre,
                'profesor': asignatura.profesor if asignatura.profesor else curso.profesor,
                'prom_actividades': round(prom_act, 2),
                'nota_proyecto': v_proy,
                'nota_examen': v_exam,
                'nota_final': round(nota_final, 2),
                'estado': 'Aprobado' if nota_final >= 7 else 'Reprobado'
            })
            promedio_general_suma += nota_final
            total_materias += 1
    
    promedio_general = promedio_general_suma / total_materias if total_materias > 0 else 0

    context = {
        'estudiante': matricula.estudiante,
        'curso': curso,
        'matricula': matricula,
        'boleta_items': boleta_items,
        'promedio_general': round(promedio_general, 2),
        'fecha': datetime.now().date(),
    }
    return render(request, 'registro_calificaciones/boleta_impresion.html', context)


# ============================================
# 2. ESTUDIANTES Y MATRÍCULAS
# ============================================

@login_required
def lista_estudiantes(request):
    form_busqueda = BusquedaEstudianteForm(request.GET or None)
    estudiantes = Estudiante.objects.all().select_related('usuario').order_by('-id')

    if form_busqueda.is_valid():
        termino = form_busqueda.cleaned_data.get('termino_busqueda')
        if termino:
            estudiantes = estudiantes.filter(
                Q(usuario__first_name__icontains=termino) |
                Q(usuario__last_name__icontains=termino) |
                Q(cedula__icontains=termino)
            )

    paginator = Paginator(estudiantes, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'registro_calificaciones/estudiante_list.html', {
        'page_obj': page_obj,
        'form_busqueda': form_busqueda
    })

@login_required
def crear_estudiante(request):
    if request.method == 'POST':
        form = EstudianteForm(request.POST)
        if form.is_valid():
            estudiante = form.save()
            return redirect('registro_calificaciones:matricular_estudiante_curso', estudiante_id=estudiante.id)
    else:
        form = EstudianteForm()
    return render(request, 'registro_calificaciones/estudiante_form.html', {'form': form, 'titulo': 'Crear Estudiante', 'accion': 'crear'})

@login_required
def editar_estudiante(request, pk):
    estudiante = get_object_or_404(Estudiante, pk=pk)
    if request.method == 'POST':
        form = EstudianteForm(request.POST, instance=estudiante)
        if form.is_valid():
            form.save()
            messages.success(request, 'Estudiante actualizado.')
            return redirect('registro_calificaciones:detalle_estudiante', pk=pk)
    else:
        form = EstudianteForm(instance=estudiante)
    return render(request, 'registro_calificaciones/estudiante_form.html', {'form': form, 'titulo': 'Editar Estudiante', 'accion': 'editar'})

@login_required
def eliminar_estudiante(request, pk):
    estudiante = get_object_or_404(Estudiante, pk=pk)
    if request.method == 'POST':
        estudiante.delete()
        messages.success(request, 'Estudiante eliminado.')
        return redirect('registro_calificaciones:lista_estudiantes')
    return render(request, 'registro_calificaciones/estudiante_confirm_delete.html', {'estudiante': estudiante})

@login_required
def detalle_estudiante(request, pk):
    estudiante = get_object_or_404(Estudiante, pk=pk)
    matriculas = Matricula.objects.filter(estudiante=estudiante).select_related('curso')
    # Últimas calificaciones para mostrar en el perfil
    calificaciones = Calificacion.objects.filter(matricula__estudiante=estudiante).order_by('-fecha_registro')[:10]

    return render(request, 'registro_calificaciones/estudiante_detail.html', {
        'estudiante': estudiante,
        'matriculas': matriculas,
        'calificaciones': calificaciones
    })

@login_required
def matricular_estudiante_curso(request, estudiante_id):
    estudiante = get_object_or_404(Estudiante, pk=estudiante_id)
    if request.method == 'POST':
        form = MatriculaForm(request.POST)
        if form.is_valid():
            matricula = form.save(commit=False)
            matricula.estudiante = estudiante
            matricula.save()
            messages.success(request, f'Matriculado en {matricula.curso}')
            return redirect('registro_calificaciones:detalle_estudiante', pk=estudiante_id)
    else:
        form = MatriculaForm(initial={'estudiante': estudiante})
    
    return render(request, 'registro_calificaciones/matricular_estudiante.html', {'form': form, 'estudiante': estudiante})

@login_required
def lista_matriculas(request):
    matriculas = Matricula.objects.all().select_related('estudiante', 'curso')
    paginator = Paginator(matriculas, 15)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'registro_calificaciones/matricula_list.html', {'page_obj': page_obj})

@login_required
def crear_matricula(request):
    if request.method == 'POST':
        form = MatriculaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('registro_calificaciones:lista_matriculas')
    else:
        form = MatriculaForm()
    return render(request, 'registro_calificaciones/matricula_form.html', {'form': form, 'titulo': 'Crear Matrícula'})

@login_required
def editar_matricula(request, pk):
    matricula = get_object_or_404(Matricula, pk=pk)
    if request.method == 'POST':
        form = MatriculaForm(request.POST, instance=matricula)
        if form.is_valid():
            form.save()
            return redirect('registro_calificaciones:lista_matriculas')
    else:
        form = MatriculaForm(instance=matricula)
    return render(request, 'registro_calificaciones/matricula_form.html', {'form': form, 'titulo': 'Editar Matrícula'})

@login_required
def eliminar_matricula(request, pk):
    matricula = get_object_or_404(Matricula, pk=pk)
    if request.method == 'POST':
        matricula.delete()
        return redirect('registro_calificaciones:lista_matriculas')
    return render(request, 'registro_calificaciones/matricula_confirm_delete.html', {'matricula': matricula})


# ============================================
# 3. CALIFICACIONES (INDIVIDUAL Y MÚLTIPLE)
# ============================================

@login_required
def registrar_calificacion_estudiante(request, estudiante_id):
    """
    Formulario individual para calificar a un estudiante específico.
    Procesa las notas y genera un resumen ordenado por Trimestres y Asignaturas.
    """
    estudiante = get_object_or_404(Estudiante, pk=estudiante_id)

    # 1. Buscamos matrícula activa
    matricula = Matricula.objects.filter(estudiante=estudiante, estado='activo').first()

    if request.method == 'POST':
        form = CalificacionForm(request.POST)
        if form.is_valid():
            calificacion = form.save(commit=False)
            
            if not matricula:
                messages.error(request, "El estudiante no tiene matrícula activa.")
                return redirect('registro_calificaciones:lista_estudiantes')

            if calificacion.asignatura.curso != matricula.curso:
                messages.error(request, "La asignatura seleccionada no corresponde al curso del estudiante.")
                return render(request, 'registro_calificaciones/calificacion_form.html', {'form': form, 'estudiante': estudiante})

            calificacion.matricula = matricula

            try:
                profesor = Profesor.objects.get(usuario=request.user)
                calificacion.profesor = profesor
            except Profesor.DoesNotExist:
                if request.user.is_superuser or request.user.is_staff:
                    calificacion.profesor = calificacion.asignatura.curso.profesor
                    messages.warning(request, "Nota registrada como Administrador.")
                else:
                    messages.error(request, "Error: Tu usuario no tiene perfil de Profesor.")
                    return render(request, 'registro_calificaciones/calificacion_form.html', {'form': form, 'estudiante': estudiante})
            
            calificacion.save()
            messages.success(request, f'Calificación guardada para {calificacion.asignatura.nombre} ({calificacion.get_periodo_academico_display()}).')
            return redirect('registro_calificaciones:registrar_calificacion_estudiante', estudiante_id=estudiante.id)
    else:
        form = CalificacionForm()
        if matricula:
            form.fields['asignatura'].queryset = Asignatura.objects.filter(curso=matricula.curso)
    
    # --- LÓGICA DE HISTORIAL Y PROMEDIOS POR TRIMESTRE ---
    # Estructura: resumen_trimestres = { 'T1': [ {asignatura: Lengua, notas: [], prom: 9}, ... ], 'T2': ... }
    
    resumen_trimestres = {'T1': [], 'T2': [], 'T3': []}
    
    if matricula:
        # Obtenemos todas las asignaturas que tienen al menos una nota
        asignaturas_con_notas = Asignatura.objects.filter(calificaciones__matricula=matricula).distinct()
        
        trimestres = [('T1', 'Trimestre 1'), ('T2', 'Trimestre 2'), ('T3', 'Trimestre 3')]
        
        for codigo_tri, nombre_tri in trimestres:
            datos_por_asignatura = []
            
            for asignatura in asignaturas_con_notas:
                # Obtenemos las notas de ESTA asignatura en ESTE trimestre
                notas = Calificacion.objects.filter(
                    matricula=matricula, 
                    asignatura=asignatura, 
                    periodo_academico=codigo_tri
                ).order_by('-fecha_registro')
                
                if notas.exists():
                    # --- CÁLCULO DE PROMEDIO (70/30) ---
                    # 1. Promedio de Actividades
                    actividades = notas.filter(tipo_evaluacion='actividad')
                    prom_actividades = actividades.aggregate(prom=Avg('nota'))['prom'] or 0
                    
                    # 2. Promedio de Evaluaciones (Examen/Proyecto)
                    evaluaciones = notas.filter(tipo_evaluacion__in=['proyecto', 'examen'])
                    prom_evaluaciones = evaluaciones.aggregate(prom=Avg('nota'))['prom'] or 0
                    
                    # 3. Nota Final del Trimestre
                    prom_act_val = float(prom_actividades)
                    prom_eval_val = float(prom_evaluaciones)
                    nota_final = (prom_act_val * 0.70) + (prom_eval_val * 0.30)
                    
                    datos_por_asignatura.append({
                        'asignatura': asignatura,
                        'notas': notas,
                        'prom_actividades': round(prom_act_val, 2),
                        'prom_evaluaciones': round(prom_eval_val, 2),
                        'promedio_final': round(nota_final, 2)
                    })
            
            resumen_trimestres[codigo_tri] = datos_por_asignatura

    return render(request, 'registro_calificaciones/calificacion_form.html', {
        'form': form, 
        'titulo': f'Calificar a {estudiante}',
        'subtitulo': f'Curso: {matricula.curso if matricula else "Sin curso"}',
        'estudiante': estudiante,
        # Pasamos el diccionario organizado
        'resumen_trimestres': resumen_trimestres 
    })

@login_required
def registro_multiple_calificaciones(request):
    """
    Carga masiva de notas. Requiere Curso y Asignatura.
    """
    if request.method == 'POST':
        form = RegistroMultipleCalificacionesForm(request.POST)
        if form.is_valid():
            curso = form.cleaned_data['curso']
            asignatura = form.cleaned_data.get('asignatura') 
            tipo_eval = form.cleaned_data['tipo_evaluacion']
            periodo = form.cleaned_data['periodo_academico']
            
            if not asignatura and request.POST.get('asignatura'):
                 asignatura = get_object_or_404(Asignatura, pk=request.POST.get('asignatura'))

            matriculas = Matricula.objects.filter(curso=curso, estado='activo')
            data_raw = request.POST.get('calificaciones', '{}')
            
            try:
                data_dict = json.loads(data_raw)
                count = 0
                
                try:
                    profesor = Profesor.objects.get(usuario=request.user)
                except Profesor.DoesNotExist:
                    profesor = curso.profesor

                for matricula in matriculas:
                    sid = str(matricula.estudiante.id)
                    if sid in data_dict:
                        nota = data_dict[sid].get('nota')
                        if nota:
                            if asignatura:
                                Calificacion.objects.update_or_create(
                                    matricula=matricula,
                                    asignatura=asignatura,
                                    tipo_evaluacion=tipo_eval,
                                    periodo_academico=periodo,
                                    defaults={
                                        'nota': float(nota),
                                        'profesor': profesor,
                                        # Agregamos nombre genérico si es masivo
                                        'nombre_actividad': 'Carga Masiva' 
                                    }
                                )
                                count += 1
                messages.success(request, f"{count} notas registradas.")
                return redirect('registro_calificaciones:gestionar_notas_curso', curso_id=curso.id)
            except Exception as e:
                messages.error(request, f"Error al guardar: {e}")
    else:
        form = RegistroMultipleCalificacionesForm()

    return render(request, 'registro_calificaciones/registro_multiple_form.html', {'form': form, 'titulo': 'Carga Masiva de Notas'})

@login_required
def lista_calificaciones(request):
    calificaciones = Calificacion.objects.all().order_by('-fecha_registro')
    paginator = Paginator(calificaciones, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'registro_calificaciones/calificacion_list.html', {'page_obj': page_obj})

@login_required
def crear_calificacion(request):
    if request.method == 'POST':
        form = CalificacionForm(request.POST)
        if form.is_valid():
            messages.warning(request, "Usa la vista de perfil de estudiante para mayor seguridad.")
            return redirect('registro_calificaciones:lista_calificaciones')
    else:
        form = CalificacionForm()
    return render(request, 'registro_calificaciones/calificacion_form.html', {'form': form, 'titulo': 'Crear Calificación'})

@login_required
def editar_calificacion(request, pk):
    calificacion = get_object_or_404(Calificacion, pk=pk)
    if request.method == 'POST':
        form = CalificacionForm(request.POST, instance=calificacion)
        if form.is_valid():
            form.save()
            return redirect('registro_calificaciones:lista_calificaciones')
    else:
        form = CalificacionForm(instance=calificacion)
    return render(request, 'registro_calificaciones/calificacion_form.html', {'form': form, 'titulo': 'Editar Calificación'})

@login_required
def eliminar_calificacion(request, pk):
    calificacion = get_object_or_404(Calificacion, pk=pk)
    if request.method == 'POST':
        calificacion.delete()
        return redirect('registro_calificaciones:lista_calificaciones')
    return render(request, 'registro_calificaciones/calificacion_confirm_delete.html', {'calificacion': calificacion})


# ============================================
# 4. PROFESORES Y CURSOS
# ============================================

@login_required
def lista_profesores(request):
    profesores = Profesor.objects.all()
    return render(request, 'registro_calificaciones/profesor_list.html', {'profesores': profesores})

@login_required
def crear_profesor(request):
    if request.method == 'POST':
        form = ProfesorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('registro_calificaciones:lista_profesores')
    else:
        form = ProfesorForm()
    return render(request, 'registro_calificaciones/profesor_form.html', {'form': form, 'titulo': 'Crear Profesor'})

@login_required
def editar_profesor(request, pk):
    profesor = get_object_or_404(Profesor, pk=pk)
    if request.method == 'POST':
        form = ProfesorForm(request.POST, instance=profesor)
        if form.is_valid():
            form.save()
            return redirect('registro_calificaciones:lista_profesores')
    else:
        form = ProfesorForm(instance=profesor)
    return render(request, 'registro_calificaciones/profesor_form.html', {'form': form, 'titulo': 'Editar Profesor'})

@login_required
def eliminar_profesor(request, pk):
    profesor = get_object_or_404(Profesor, pk=pk)
    if request.method == 'POST':
        profesor.delete()
        return redirect('registro_calificaciones:lista_profesores')
    return render(request, 'registro_calificaciones/profesor_confirm_delete.html', {'profesor': profesor})

@login_required
def lista_cursos(request):
    cursos = Curso.objects.all()
    return render(request, 'registro_calificaciones/curso_list.html', {'cursos': cursos})

@login_required
def crear_curso(request):
    if request.method == 'POST':
        form = CursoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('registro_calificaciones:lista_cursos')
    else:
        form = CursoForm()
    return render(request, 'registro_calificaciones/curso_form.html', {'form': form, 'titulo': 'Crear Curso'})

@login_required
def editar_curso(request, pk):
    curso = get_object_or_404(Curso, pk=pk)
    if request.method == 'POST':
        form = CursoForm(request.POST, instance=curso)
        if form.is_valid():
            form.save()
            return redirect('registro_calificaciones:lista_cursos')
    else:
        form = CursoForm(instance=curso)
    return render(request, 'registro_calificaciones/curso_form.html', {'form': form, 'titulo': 'Editar Curso'})

@login_required
def eliminar_curso(request, pk):
    curso = get_object_or_404(Curso, pk=pk)
    if request.method == 'POST':
        curso.delete()
        return redirect('registro_calificaciones:lista_cursos')
    return render(request, 'registro_calificaciones/curso_confirm_delete.html', {'curso': curso})


# ============================================
# 5. DASHBOARD, API Y REPORTES
# ============================================

@login_required
def dashboard_calificaciones(request):
    total_estudiantes = Estudiante.objects.count()
    total_cursos = Curso.objects.count()
    total_asignaturas = Asignatura.objects.count()
    return render(request, 'registro_calificaciones/dashboard.html', {
        'total_estudiantes': total_estudiantes, 
        'total_cursos': total_cursos,
        'total_asignaturas': total_asignaturas
    })

@login_required
def obtener_estudiantes_curso(request, curso_id):
    """
    API JSON para actualizar selects dinámicos en el frontend
    """
    curso = get_object_or_404(Curso, pk=curso_id)
    asignaturas = list(curso.asignaturas.all().values('id', 'nombre'))
    
    matriculas = Matricula.objects.filter(curso=curso, estado='activo')
    estudiantes = []
    for m in matriculas:
        estudiantes.append({
            'id': m.estudiante.id,
            'nombre': str(m.estudiante)
        })
        
    return JsonResponse({
        'estudiantes': estudiantes,
        'asignaturas': asignaturas
    })

@login_required
def lista_reportes_calificaciones(request):
    reportes = ReporteCalificaciones.objects.all().order_by('-fecha_generacion')
    return render(request, 'registro_calificaciones/reporte_list.html', {'reportes': reportes})

@login_required
def generar_reporte_calificaciones(request):
    if request.method == 'POST':
        form = ReporteCalificacionesForm(request.POST)
        if form.is_valid():
            reporte = form.save(commit=False)
            reporte.generado_por = request.user
            reporte.save()
            messages.success(request, 'Reporte generado (simulado).')
            return redirect('registro_calificaciones:lista_reportes_calificaciones')
    else:
        form = ReporteCalificacionesForm()
    return render(request, 'registro_calificaciones/generar_reporte.html', {'form': form, 'titulo': 'Generar Reporte'})