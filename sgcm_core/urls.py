from django.contrib import admin
from django.urls import path, include
from django.views.generic.base import TemplateView
from dashboard import views as dashboard_views
from usuarios import views as usuarios_views
from citas import views as citas_views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('cuentas/', include('django.contrib.auth.urls')),
    
    # Rutas Públicas
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    path('contacto/', dashboard_views.contacto_view, name='contacto'),
    
    # Rutas del Panel de Administración
    path('dashboard/', dashboard_views.panel_principal, name='dashboard'),
    
    # <-- 2. Nueva ruta para la gestión de usuarios
    path('dashboard/usuarios/', usuarios_views.lista_usuarios, name='lista_usuarios'), 

    path('dashboard/usuarios/editar/<int:id>/', usuarios_views.editar_usuario, name='editar_usuario'),
    path('dashboard/usuarios/eliminar/<int:id>/', usuarios_views.eliminar_usuario, name='eliminar_usuario'),
    path('dashboard/citas/', citas_views.lista_citas, name='lista_citas'),
    path('dashboard/citas/editar/<int:id>/', citas_views.editar_cita, name='editar_cita'),
    path('dashboard/citas/eliminar/<int:id>/', citas_views.eliminar_cita, name='eliminar_cita'),

    path('dashboard/paciente/<int:id>/', usuarios_views.expediente_paciente, name='expediente_paciente'),

    path('dashboard/reportes/', dashboard_views.reportes_view, name='reportes'),
    # NUEVA RUTA: Perfil del paciente
    path('perfil/', usuarios_views.perfil_paciente, name='perfil_paciente'),
    # NUEVA RUTA: Ver perfil genérico de cualquier empleado
    path('usuarios/perfil/<int:id>/', usuarios_views.ver_perfil_empleado, name='ver_perfil_empleado'),

   # --- RUTAS PARA RECUPERAR CONTRASEÑA ---
    path('recuperar-password/', 
         auth_views.PasswordResetView.as_view(template_name='registration/password_reset_form.html'), 
         name='password_reset'),
         
    path('recuperar-password/enviado/', 
         auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), 
         name='password_reset_done'),
         
    path('reset/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'), 
         name='password_reset_confirm'),
         
    path('recuperar-password/completo/', 
         auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), 
         name='password_reset_complete'), # <-- Este cierre debe ir aquí arriba

   # NUEVAS RUTAS PARA CITAS
    path('dashboard/citas/cambiar-estado/<int:id>/', citas_views.cambiar_estado_rapido, name='cambiar_estado_cita'),
    path('dashboard/citas/api/horarios/', citas_views.api_horarios_disponibles, name='api_horarios_disponibles'),

]