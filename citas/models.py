from django.db import models
from simple_history.models import HistoricalRecords

from django.conf import settings

class Cita(models.Model):
    ESTADOS_CITA = (
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('en_curso', 'En Curso'),      # NUEVO
        ('completada', 'Completada'),
        ('ausente', 'Ausente'),        # NUEVO
        ('cancelada', 'Cancelada'),
    )

    paciente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='citas_como_paciente')
    medico = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='citas_como_medico', limit_choices_to={'tipo_usuario': 'medico'})
    fecha = models.DateField()
    hora = models.TimeField()
    motivo = models.CharField(max_length=255)
    estado = models.CharField(max_length=20, choices=ESTADOS_CITA, default='pendiente')
    creado_en = models.DateTimeField(auto_now_add=True)
    history = HistoricalRecords()

    def __str__(self):
        return f"Cita: {self.paciente} con {self.medico} - {self.fecha}"