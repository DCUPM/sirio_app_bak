from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from django_resized import ResizedImageField
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator


class UserProfile(models.Model):
    user = models.OneToOneField(User, related_name='userprofile', on_delete=models.CASCADE, null=False, default=None)
    nombre = models.CharField(max_length=50, blank=True, null=True)
    apellidos = models.CharField(max_length=50, blank=True, null=True)
    dni_nie_pasaporte = models.CharField(max_length=9, blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    profile_picture = ResizedImageField(
        upload_to=f'images/user_images/',
        blank=True, null=True)

    class Hogar(models.IntegerChoices):
        PILI = 0, _('Pili Bergé')
        MECHU = 1, _('Mechu Herrero')

    hogar = models.IntegerField(default=0, choices=Hogar.choices)

    class Tipo(models.IntegerChoices):
        NNA = 0, _('NNA')
        TUTOR = 1, _('Tutor')

    tipo = models.IntegerField(default=0, choices=Tipo.choices)

    objects = models.Manager()

    @receiver(post_save, sender=User)
    def create_user_profile(sender, instance, created, **kwargs):
        if created:
            UserProfile.objects.create(user=instance)

    @receiver(post_save, sender=User)
    def save_user_profile(sender, instance, **kwargs):
        instance.userprofile.save()

    def __str__(self):
        return f'{self.user.username} + Profile'

    def get_full_name(self):
        return str(self.nombre) + str(self.apellidos)

    def get_short_name(self):
        return self.nombre


class Task(models.Model):
    cabecera = models.CharField(max_length=50, null=True, blank=True)
    cuerpo = models.CharField(max_length=50, null=True, blank=True)
    fecha_inicio = models.DateField()
    puntos = models.IntegerField(default=0)  # added points attribute
    estado = models.IntegerField(default=0, choices=[
        (0, _('Inactivo')),
        (1, _('Activo')),
    ])

    class Meta:
        abstract = True  # make Task an abstract base class

    def __str__(self):
        return f'{self.cabecera}'


class NormalTask(Task):
    user = models.ManyToManyField(User, related_name='normal_tasks', default=None)
    periodicidad = models.IntegerField(default=0, choices=[
        (0, _('Diaria')),
        (1, _('Semanal')),
        (2, _('Mensual')),
        (3, _('Anual')),
    ])

    def __str__(self):
        return f'{self.cabecera} - {self.periodicidad}'


class PunctualTask(Task):
    user = models.ForeignKey(User, related_name='punctual_tasks', on_delete=models.CASCADE)
    fecha = models.DateField()  # specific date for punctual tasks
    ubicacion = models.CharField(max_length=50, null=True, blank=True)  # location for punctual tasks
    puntos = models.IntegerField(default=0, validators=[MinValueValidator(0)])  # added points attribute

    def __str__(self):
        return f'{self.cabecera} - {self.fecha}'


class TaskAssignment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='task_assignments')
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='assignments')
    assignment_date = models.DateField()
    completion_date = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'task',)

    def __str__(self):
        return f'{self.user.username} - {self.task.cabecera} - {self.assignment_date} - {self.completion_date}'


class Event(Task):
    users = models.ManyToManyField(User, related_name='events', default=None)
    fecha_inicio = models.DateField()  # start date for events
    fecha_fin = models.DateField()  # end date for events
    limite_integrantes = models.SmallIntegerField(null=True, default=1)  # limit of participants
    ubicacion = models.CharField(max_length=50, null=True, blank=True)  # location for events
    puntos = models.IntegerField(default=0, validators=[MinValueValidator(0)])  # added points attribute

    def duration(self):
        return self.fecha_fin - self.fecha_inicio

    def __str__(self):
        return f'{self.cabecera} - {self.fecha_inicio} - {self.fecha_fin}'
