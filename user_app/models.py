from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from django_resized import ResizedImageField
from django.utils.translation import gettext_lazy as _

from ABvX import settings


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
    user = models.OneToOneField(User, related_name='task', on_delete=models.CASCADE, null=True, default=None)
    cabecera = models.CharField(max_length=50, null=True, blank=True)
    cuerpo = models.CharField(max_length=50, null=True, blank=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()

    class Tipo(models.IntegerChoices):
        DIARIA = 0, _('Diaria')
        SEMANAL = 1, _('Semanal')
        MENSUAL = 2, _('Mensual')
        ANUAL = 3, _('Anual')

    tipo = models.IntegerField(default=0, choices=Tipo.choices)

    class Estado(models.IntegerChoices):
        INACTIVO = 0, _('Inactivo')
        ACTIVO = 1, _('Active')
        EN_PROCESO = 2, _('En Proceso')
        COMPLETADO = 3, _('Completado')

    estado = models.IntegerField(default=0, choices=Estado.choices)

    objects = models.Manager()

    def __str__(self):
        return f'{self.cabecera}'


class Event(models.Model):
    user = models.ManyToManyField(User, related_name='event', default=None)
    cabecera = models.CharField(max_length=50, null=True, blank=True)
    cuerpo = models.CharField(max_length=50, null=True, blank=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    limite_integrantes = models.SmallIntegerField(null=True, default=1)
    ubicacion = models.CharField(max_length=50, null=True, blank=True)

    class Tipo(models.IntegerChoices):
        INDIVIDUAL = 0, _('Individual')
        GRUPAL = 1, _('Grupal')

    tipo = models.IntegerField(default=0, choices=Tipo.choices)

    class Estado(models.IntegerChoices):
        INACTIVO = 0, _('Inactivo')
        EN_PREPARACION = 1, _('En Preparacion')
        ACTIVO = 2, _('Activo')
        EN_PROCESO = 3, _('En Proceso')
        COMPLETADO = 4, _('Completado')

    estado = models.IntegerField(default=0, choices=Estado.choices)

    objects = models.Manager()

    def __str__(self):
        return f'{self.cabecera}'
