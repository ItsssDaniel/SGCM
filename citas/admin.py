from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import Cita

class CitaAdmin(SimpleHistoryAdmin):
    list_display = ('paciente', 'medico', 'fecha', 'hora', 'estado')
    list_filter = ('estado', 'fecha', 'medico')
    search_fields = ('paciente__username', 'medico__username', 'motivo')

admin.site.register(Cita, CitaAdmin)