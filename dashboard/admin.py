from django.contrib import admin
from .models import MensajeContacto

class MensajeContactoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'email', 'fecha_envio', 'leido')
    list_filter = ('leido', 'fecha_envio')
    search_fields = ('nombre', 'email', 'mensaje')
    
    # Esto hace que el campo "mensaje" sea de solo lectura para no alterarlo
    readonly_fields = ('nombre', 'email', 'mensaje', 'fecha_envio')

admin.site.register(MensajeContacto, MensajeContactoAdmin)