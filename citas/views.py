from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.contrib import messages
from django.db.models import Count
from .models import Cita
import json
from django.utils import timezone
from datetime import datetime, timedelta
from django.http import JsonResponse
from usuarios.models import Usuario

def admin_medico_recepcionista_required(view_func):
    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.tipo_usuario in ['administrador', 'medico', 'recepcionista']:
            return view_func(request, *args, **kwargs)
        else:
            raise PermissionDenied
    return wrap

@login_required
@admin_medico_recepcionista_required
def lista_citas(request):
    ahora = timezone.localtime(timezone.now())
    
    # === MAGIA 1: TOLERANCIA DE 5 MINUTOS (EVALUACIÓN PEREZOSA) ===
    # Buscamos citas pendientes/confirmadas cuya fecha sea HOY o ANTES
    citas_activas = Cita.objects.filter(estado__in=['pendiente', 'confirmada'], fecha__lte=ahora.date())
    
    for c in citas_activas:
        # Combinamos la fecha y hora de la cita en un solo objeto para comparar
        fecha_hora_cita = timezone.make_aware(datetime.combine(c.fecha, c.hora))
        limite_tolerancia = fecha_hora_cita + timedelta(minutes=5)
        
        # Si el paciente no fue registrado como "en curso" a tiempo, pasa a ausente
        if ahora > limite_tolerancia:
            c.estado = 'ausente'
            c.save()
    # ==============================================================

    # Si el usuario envió el formulario para crear una cita...
    if request.method == 'POST':
        paciente_id = request.POST.get('paciente')
        medico_id = request.POST.get('medico')
        fecha = request.POST.get('fecha')
        hora = request.POST.get('hora')
        motivo = request.POST.get('motivo')
        estado = request.POST.get('estado')

        # --- NUEVO CANDADO DE SEGURIDAD ---
        if not hora:
            messages.error(request, "Error: Debes seleccionar un horario disponible antes de agendar.")
            return redirect('lista_citas')
        # ----------------------------------

        # Buscamos los objetos reales del Paciente y el Médico en la BD
        paciente = get_object_or_404(Usuario, id=paciente_id)
        medico = get_object_or_404(Usuario, id=medico_id)

        # Creamos la nueva cita
        Cita.objects.create(
            paciente=paciente,
            medico=medico,
            fecha=fecha,
            hora=hora,
            motivo=motivo,
            estado=estado
        )
        
        messages.success(request, f"¡Cita agendada para el paciente {paciente.first_name}!")
        return redirect('lista_citas')

    # Si es una petición GET normal, cargamos la página con PAGINACIÓN
    citas_lista = Cita.objects.all().order_by('-fecha', '-hora')
    medicos = Usuario.objects.filter(tipo_usuario='medico')
    pacientes = Usuario.objects.filter(tipo_usuario='paciente')
    
    paginator = Paginator(citas_lista, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'medicos': medicos,
        'pacientes': pacientes,
        'total_citas': citas_lista.count(),
        'hoy': ahora.strftime('%Y-%m-%d'), # Bloquea los días pasados en el calendario
    }
    
    return render(request, 'lista_citas.html', context)

# --- VISTA PARA EDITAR CITA DESDE EL MODAL ---
@login_required
@admin_medico_recepcionista_required
def editar_cita(request, id):
    if request.method == 'POST':
        cita = get_object_or_404(Cita, id=id)
        
        cita.paciente_id = request.POST.get('paciente')
        cita.medico_id = request.POST.get('medico')
        cita.fecha = request.POST.get('fecha')
        cita.hora = request.POST.get('hora')
        cita.motivo = request.POST.get('motivo')
        cita.estado = request.POST.get('estado')
        
        cita.save()
        messages.success(request, f"¡Cita del paciente {cita.paciente.first_name} actualizada correctamente!")
        
    return redirect('lista_citas')

# --- VISTA PARA ELIMINAR CITA ---
@login_required
def eliminar_cita(request, id):
    if request.user.tipo_usuario != 'administrador':
        raise PermissionDenied
        
    if request.method == 'POST':
        cita = get_object_or_404(Cita, id=id)
        nombre_paciente = cita.paciente.first_name
        cita.delete()
        messages.success(request, f"La cita de {nombre_paciente} ha sido eliminada del sistema.")
            
    return redirect('lista_citas')

# --- REPORTES ---
@login_required
def reportes(request):
    if request.user.tipo_usuario not in ['administrador', 'recepcionista']:
        raise PermissionDenied

    citas = Cita.objects.all().order_by('-fecha', '-hora')

    total_general = citas.count()
    confirmadas = citas.filter(estado='confirmada').count()
    pendientes = citas.filter(estado='pendiente').count()
    completadas = citas.filter(estado='completada').count()
    canceladas = citas.filter(estado='cancelada').count()

    chart_estados_labels = ['Confirmadas', 'Pendientes', 'Completadas', 'Canceladas']
    chart_estados_data = [confirmadas, pendientes, completadas, canceladas]

    citas_por_medico = citas.values('medico__last_name', 'medico__first_name').annotate(total=Count('id'))
    
    chart_medicos_labels = []
    chart_medicos_data = []
    for item in citas_por_medico:
        nombre_doc = item.get('medico__first_name', '') or item.get('medico__last_name', '')
        chart_medicos_labels.append(f"Dr(a). {nombre_doc}")
        chart_medicos_data.append(item['total'])

    context = {
        'citas': citas,
        'total_general': total_general,
        'confirmadas': confirmadas,
        'pendientes': pendientes,
        'completadas': completadas,
        'canceladas': canceladas,
        'chart_estados_labels': json.dumps(chart_estados_labels),
        'chart_estados_data': json.dumps(chart_estados_data),
        'chart_medicos_labels': json.dumps(chart_medicos_labels),
        'chart_medicos_data': json.dumps(chart_medicos_data),
    }
    
    return render(request, 'reportes.html', context)

# === MAGIA 2: CAMBIO DE ESTADO RÁPIDO DESDE LA TABLA ===
@login_required
@admin_medico_recepcionista_required
def cambiar_estado_rapido(request, id):
    if request.method == 'POST':
        cita = get_object_or_404(Cita, id=id)
        nuevo_estado = request.POST.get('nuevo_estado')
        cita.estado = nuevo_estado
        cita.save()
        messages.success(request, f"El estado de la cita se actualizó a {nuevo_estado.replace('_', ' ').title()}.")
    return redirect('lista_citas')

# === MAGIA 3: API PARA DEVOLVER HORAS OCUPADAS AL JAVASCRIPT ===
@login_required
@admin_medico_recepcionista_required
def api_horarios_disponibles(request):
    medico_id = request.GET.get('medico')
    fecha = request.GET.get('fecha')
    
    if medico_id and fecha:
        try:
            # Excluimos canceladas y ausentes
            citas_ocupadas = Cita.objects.filter(
                medico_id=medico_id, 
                fecha=fecha
            ).exclude(estado__in=['cancelada', 'ausente'])
            
            # Enviamos las horas en formato HH:MM
            horas_ocupadas = [c.hora.strftime('%H:%M') for c in citas_ocupadas]
            return JsonResponse({'ocupadas': horas_ocupadas})
        except Exception as e:
            # Si hay un error interno, lo mandamos para saber qué pasó
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'ocupadas': []})