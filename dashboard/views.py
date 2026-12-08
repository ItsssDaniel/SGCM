import json
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count # <-- Importamos Count para agrupar datos
from .models import MensajeContacto
from usuarios.models import Usuario
from citas.models import Cita

@login_required
def panel_principal(request):
    if request.user.tipo_usuario == 'paciente':
       return redirect('perfil_paciente')

    # 1. Tarjetas de métricas (lo que ya tenías)
    total_medicos = Usuario.objects.filter(tipo_usuario='medico').count()
    total_pacientes = Usuario.objects.filter(tipo_usuario='paciente').count()
    total_citas = Cita.objects.count()
    mensajes_nuevos = MensajeContacto.objects.filter(leido=False).count()
    
    # 2. Datos para el Gráfico de Usuarios (Barras)
    usuarios_agrupados = Usuario.objects.values('tipo_usuario').annotate(total=Count('id'))
    roles_labels = [u['tipo_usuario'].replace('_', ' ').title() for u in usuarios_agrupados]
    roles_data = [u['total'] for u in usuarios_agrupados]
    
    # 3. Datos para el Gráfico de Citas (Pastel)
    citas_agrupadas = Cita.objects.values('estado').annotate(total=Count('id'))
    estados_labels = [c['estado'].title() for c in citas_agrupadas]
    estados_data = [c['total'] for c in citas_agrupadas]
    
    context = {
        'total_medicos': total_medicos,
        'total_pacientes': total_pacientes,
        'total_citas': total_citas,
        'mensajes_nuevos': mensajes_nuevos,
        # Convertimos las listas de Python a formato JSON para que JavaScript pueda leerlas:
        'roles_labels': json.dumps(roles_labels),
        'roles_data': json.dumps(roles_data),
        'estados_labels': json.dumps(estados_labels),
        'estados_data': json.dumps(estados_data),
    }
    
    return render(request, 'dashboard.html', context)

def contacto_view(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        email = request.POST.get('email')
        mensaje = request.POST.get('mensaje')
        
        # 2. Guardamos el mensaje en la base de datos
        MensajeContacto.objects.create(
            nombre=nombre,
            email=email,
            mensaje=mensaje
        )
        
        # 3. La alerta de éxito se mantiene igual
        messages.success(request, f'¡Mensaje enviado con éxito! Gracias {nombre}.')
        return redirect('contacto')
        
    return render(request, 'contacto.html')

@login_required
def reportes_view(request):
    # Traemos todas las citas para la tabla del reporte
    todas_las_citas = Cita.objects.all().order_by('-fecha', '-hora')
    
    # Calculamos las estadísticas rápidas agrupando por estado
    estadisticas = Cita.objects.values('estado').annotate(total=Count('id'))
    
    # Convertimos la consulta en un diccionario fácil de usar en el HTML
    conteo_estados = {item['estado']: item['total'] for item in estadisticas}
    
    context = {
        'citas': todas_las_citas,
        'pendientes': conteo_estados.get('pendiente', 0),
        'confirmadas': conteo_estados.get('confirmada', 0),
        'completadas': conteo_estados.get('completada', 0),
        'canceladas': conteo_estados.get('cancelada', 0),
        'total_general': todas_las_citas.count()
    }
    
    return render(request, 'reportes.html', context)