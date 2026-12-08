from django.db import models

class MensajeContacto(models.Model):
    nombre = models.CharField(max_length=100)
    email = models.EmailField()
    mensaje = models.TextField()
    fecha_envio = models.DateTimeField(auto_now_add=True) # Guarda la fecha y hora exacta
    leido = models.BooleanField(default=False) # Para saber si el administrador ya lo revisó

    def __str__(self):
        return f"Mensaje de {self.nombre} ({self.fecha_envio.strftime('%d/%m/%Y')})"