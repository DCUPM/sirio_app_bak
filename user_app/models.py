from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django_resized import ResizedImageField
from django.utils.translation import gettext_lazy as _


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=50, blank=True, null=True)
    apellidos = models.CharField(max_length=50, blank=True, null=True)
    dni_nie_pasaporte = models.CharField(max_length=9, blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    profile_picture = ResizedImageField(upload_to='profile_pics/%Y/%m', null=True, blank=True)

    class Hogar(models.IntegerChoices):
        PILI = 0, _('Pili Bergé')
        MECHU = 1, _('Mechu Herrero')

    hogar = models.IntegerField(default=0, choices=Hogar.choices)

    class Tipo(models.IntegerChoices):
        NNA = 0, _('NNA')
        TUTOR = 1, _('Tutor')

    tipo = models.IntegerField(default=0, choices=Tipo.choices)

    @receiver(post_save, sender=User)
    def create_user_profile(sender, instance, created, **kwargs):
        if created:
            Profile.objects.create(user=instance)

    @receiver(post_save, sender=User)
    def save_user_profile(sender, instance, **kwargs):
        instance.profile.save()

    def __str__(self):
        return f'{self.user.username} + Profile'

    def get_full_name(self):
        return str(self.nombre) + str(self.apellidos)

    def get_short_name(self):
        return self.nombre
