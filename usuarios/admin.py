from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from simple_history.admin import SimpleHistoryAdmin
from .models import Usuario

# Configuramos cómo se verá el usuario en el panel
class CustomUserAdmin(SimpleHistoryAdmin, UserAdmin):
    model = Usuario
    list_display = ['username', 'email', 'first_name', 'last_name', 'tipo_usuario']
    fieldsets = UserAdmin.fieldsets + (
        ('Información Adicional', {'fields': ('tipo_usuario', 'telefono', 'especialidad')}),
    )

admin.site.register(Usuario, CustomUserAdmin)