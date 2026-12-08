from django.db import models
from django.contrib.auth.models import AbstractUser
from simple_history.models import HistoricalRecords

class Usuario(AbstractUser):
    TIPOS_USUARIO = (
        ('administrador', 'Administrador'),
        ('medico', 'Médico'),
        ('paciente', 'Paciente'),
        ('recepcionista', 'Recepcionista'),
        ('personal_extra', 'Personal Extra'),
    )
    
    tipo_usuario = models.CharField(max_length=20, choices=TIPOS_USUARIO, default='paciente')
    telefono = models.CharField(max_length=15, blank=True, null=True)
    
    # Atributos exclusivos para Médicos
    especialidad = models.CharField(max_length=100, blank=True, null=True)
    cedula_profesional = models.CharField(max_length=50, blank=True, null=True)
    
    # Atributos para Empleados
    salario = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    TURNOS = (('matutino', 'Matutino'), ('vespertino', 'Vespertino'), ('nocturno', 'Nocturno'))
    turno = models.CharField(max_length=20, choices=TURNOS, blank=True, null=True)

    # NUEVO: Atributos exclusivos para Pacientes
    fecha_nacimiento = models.DateField(blank=True, null=True)
    peso = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, help_text="Peso en kg")
    altura = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True, help_text="Altura en metros")
    tipo_sangre = models.CharField(max_length=10, blank=True, null=True)
    alergias = models.TextField(blank=True, null=True)

    history = HistoricalRecords()

    def __str__(self):
        return f"{self.get_full_name()} ({self.tipo_usuario})"