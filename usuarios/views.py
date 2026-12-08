from django.shortcuts import render, redirect
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Usuario
from citas.models import Cita
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404



def admin_required(view_func):
    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.tipo_usuario == 'administrador':
            return view_func(request, *args, **kwargs)
        else:
            raise PermissionDenied # Lanza un error 403 (Acceso denegado)
    return wrap

def admin_o_recepcionista_required(view_func):
    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.tipo_usuario in ['administrador', 'recepcionista']:
            return view_func(request, *args, **kwargs)
        else:
            raise PermissionDenied
    return wrap

@login_required
def ver_perfil_empleado(request, id):
    # Buscamos al usuario al que se le dio clic
    usuario_visto = get_object_or_404(Usuario, id=id)

    # Reutilizamos tu plantilla 'perfil.html'. 
    # Enviamos al usuario bajo el nombre 'paciente' para que tu HTML actual no se rompa, 
    # pero el HTML se dará cuenta de que su "tipo_usuario" no es paciente.
    context = {
        'paciente': usuario_visto,
        'citas': None, # No enviamos historial de citas
    }
    
    return render(request, 'perfil.html', context)

@login_required
@admin_o_recepcionista_required
def lista_usuarios(request):
    if request.method == 'POST':
        # Capturamos el rol primero para las validaciones
        tipo_usuario = request.POST.get('tipo_usuario')
        
        # --- REGLA 1: MÁXIMO 5 ADMINISTRADORES ---
        if tipo_usuario == 'administrador':
            admin_count = Usuario.objects.filter(tipo_usuario='administrador').count()
            if admin_count >= 5:
                messages.error(request, "Límite de seguridad alcanzado: Solo puede haber un máximo de 5 administradores en el sistema.")
                return redirect('lista_usuarios')
        # -----------------------------------------

        # Capturamos los datos básicos
        nombres = request.POST.get('nombres')
        apellidos = request.POST.get('apellidos')
        email = request.POST.get('email')
        telefono = request.POST.get('telefono')
        
        # Capturamos las contraseñas
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        # --- REGLA 2: LÓGICA DE ESPECIALIDAD (N/A) ---
        if tipo_usuario in ['paciente', 'administrador']:
            especialidad = 'N/A'
        else:
            especialidad = request.POST.get('especialidad', 'N/A')
        # ---------------------------------------------
        
        cedula_profesional = request.POST.get('cedula_profesional', '')
        salario = request.POST.get('salario', None)
        turno = request.POST.get('turno', '')

        # Datos de Paciente
        fecha_nacimiento = request.POST.get('fecha_nacimiento') or None
        peso = request.POST.get('peso') or None
        altura = request.POST.get('altura') or None
        tipo_sangre = request.POST.get('tipo_sangre', '')
        alergias = request.POST.get('alergias', '')

        # Validaciones de seguridad
        if password != confirm_password:
            messages.error(request, "Las contraseñas no coinciden.")
            return redirect('lista_usuarios')
            
        if Usuario.objects.filter(email=email).exists():
            messages.error(request, "Este correo electrónico ya está registrado.")
            return redirect('lista_usuarios')

        # Creamos el usuario
        nuevo_usuario = Usuario.objects.create_user(
            username=email, 
            email=email,
            password=password,
            first_name=nombres,
            last_name=apellidos,
            tipo_usuario=tipo_usuario,
            telefono=telefono
        )
        
        # Asignamos la especialidad/área para todos (excepto paciente/admin que ya se forzó a 'N/A' arriba)
        nuevo_usuario.especialidad = especialidad
        
        # Asignamos los atributos extra dependiendo del rol
        if tipo_usuario == 'medico':
            nuevo_usuario.cedula_profesional = cedula_profesional
            nuevo_usuario.salario = salario if salario else None
        elif tipo_usuario in ['recepcionista', 'personal_extra']:
            nuevo_usuario.salario = salario if salario else None
            nuevo_usuario.turno = turno
        elif tipo_usuario == 'paciente':
            nuevo_usuario.fecha_nacimiento = fecha_nacimiento
            nuevo_usuario.peso = peso if peso else None
            nuevo_usuario.altura = altura if altura else None
            nuevo_usuario.tipo_sangre = tipo_sangre
            nuevo_usuario.alergias = alergias

        nuevo_usuario.save()
        messages.success(request, f"¡Usuario {nombres} registrado con éxito como {tipo_usuario.title()}!")
        return redirect('lista_usuarios')

    # === LÓGICA DE FILTRADO Y PAGINACIÓN (Petición GET) ===
    rol_filtro = request.GET.get('rol', 'todos')

    if rol_filtro != 'todos':
        lista_completa = Usuario.objects.filter(tipo_usuario=rol_filtro).order_by('-date_joined')
    else:
        lista_completa = Usuario.objects.all().order_by('-date_joined')

    paginator = Paginator(lista_completa, 10) 
    page_number = request.GET.get('page') 
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj, 
        'rol_actual': rol_filtro,
        'total_usuarios': lista_completa.count() 
    }
    return render(request, 'lista_usuarios.html', context)

@login_required
@admin_o_recepcionista_required
def editar_usuario(request, id):
    if request.method == 'POST':
        # Buscamos al usuario en la base de datos
        usuario = get_object_or_404(Usuario, id=id)
        
        # Actualizamos sus datos básicos
        usuario.tipo_usuario = request.POST.get('tipo_usuario')
        usuario.first_name = request.POST.get('nombres')
        usuario.last_name = request.POST.get('apellidos')
        usuario.email = request.POST.get('email')
        usuario.telefono = request.POST.get('telefono')
        
        # Actualizamos datos extra
        usuario.especialidad = request.POST.get('especialidad', '')
        usuario.cedula_profesional = request.POST.get('cedula_profesional', '')
        
        # Manejo especial para el salario (por si viene vacío)
        salario = request.POST.get('salario')
        usuario.salario = salario if salario else None
        usuario.turno = request.POST.get('turno', '')

        # ... (debajo de usuario.turno = ...)
        usuario.fecha_nacimiento = request.POST.get('fecha_nacimiento') or None
        
        peso = request.POST.get('peso')
        usuario.peso = peso if peso else None
        
        altura = request.POST.get('altura')
        usuario.altura = altura if altura else None
        
        usuario.tipo_sangre = request.POST.get('tipo_sangre', '')
        usuario.alergias = request.POST.get('alergias', '')

        usuario.save()

        # Guardamos en la base de datos
        usuario.save()
        messages.success(request, f"¡Usuario {usuario.first_name} actualizado correctamente!")
        
    return redirect('lista_usuarios')

# --- VISTA PARA ELIMINAR USUARIO ---
@login_required
@admin_required
def eliminar_usuario(request, id):
    if request.method == 'POST':
        usuario = get_object_or_404(Usuario, id=id)
        # Prevenimos que te borres a ti mismo por accidente
        if usuario.id == request.user.id:
            messages.error(request, "Por seguridad, no puedes eliminar tu propia cuenta.")
        else:
            nombre = usuario.get_full_name() or usuario.username
            usuario.delete()
            messages.success(request, f"El usuario {nombre} ha sido eliminado del sistema.")
            
    return redirect('lista_usuarios')

@login_required
def expediente_paciente(request, id):
    # Buscamos al paciente. Si el ID no existe o no es paciente, dará error 404 seguro.
    paciente = get_object_or_404(Usuario, id=id, tipo_usuario='paciente')
    
    # Traemos todo su historial de citas, de la más reciente a la más antigua
    historial_citas = Cita.objects.filter(paciente=paciente).order_by('-fecha', '-hora')
    
    context = {
        'paciente': paciente,
        'citas': historial_citas,
    }
    
    return render(request, 'expediente.html', context)

@login_required
def perfil_paciente(request):
    # Verificamos que el usuario logueado sea realmente un paciente
    if request.user.tipo_usuario != 'paciente':
        return redirect('dashboard') # Si es médico o admin, lo mandamos a su panel
    
    # Traemos las citas donde el paciente sea el usuario actual
    historial_citas = Cita.objects.filter(paciente=request.user).order_by('-fecha', '-hora')
    
    context = {
        'paciente': request.user,
        'citas': historial_citas,
    }
    
    return render(request, 'perfil.html', context)