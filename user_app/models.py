from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _
from django_resized import ResizedImageField
from django.utils import timezone
from django.db.models import Q
from django.core.exceptions import ObjectDoesNotExist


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

    hogar = models.IntegerField(default=0, choices=Hogar)

    class Tipo(models.IntegerChoices):
        NNA = 0, _('NNA')
        TUTOR = 1, _('Tutor')

    tipo = models.IntegerField(default=0, choices=Tipo)

    overseers = models.ManyToManyField(
        'self',
        through='Overseer',
        symmetrical=False,
        related_name='overseeing_users'
    )

    objects = models.Manager()
    DoesNotExist: type[ObjectDoesNotExist]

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


class Overseer(models.Model):
    normal_user = models.ForeignKey(
        UserProfile,
        related_name='overseen_by',
        on_delete=models.CASCADE
    )
    staff_user = models.ForeignKey(
        UserProfile,
        related_name='oversees',
        on_delete=models.CASCADE
    )

    objects = models.Manager()
    DoesNotExist: type[ObjectDoesNotExist]

    class Meta:
        unique_together = ('normal_user', 'staff_user')
        # constraints = [
        #     models.CheckConstraint(
        #         check=Q(normal_user__user__is_staff=False) & ~Q(normal_user__tipo=UserProfile.Tipo.TUTOR),
        #         name='check_normal_user_must_not_be_staff_or_tutor'
        #     ),
        #     models.CheckConstraint(
        #         check=Q(staff_user__user__is_staff=True) & Q(staff_user__tipo=UserProfile.Tipo.TUTOR),
        #         name='check_staff_user_must_be_staff_and_tutor'
        #     ),
        #     models.CheckConstraint(
        #         check=~Q(normal_user=F('staff_user')),
        #         name='check_no_self_overseeing'
        #     ),
        #     models.CheckConstraint(
        #         check=~Q(normal_user__user__is_staff=True),
        #         name='check_no_staff_overseeing_staff'
        #     ),
        #     models.CheckConstraint(
        #         check=~Q(staff_user__user__is_staff=False),
        #         name='check_no_normal_user_as_overseer'
        #     ),
        # ]

    def __str__(self):
        return f"{self.normal_user.get_full_name()} overseen by {self.staff_user.get_full_name()}"



class Objective(models.Model):
    nombre = models.CharField(max_length=250)
    descripcion = models.TextField(blank=True, null=True, max_length=1000)

    class Estado(models.IntegerChoices):
        PENDIENTE = 0, _('Pendiente')
        EN_PROCESO = 1, _('En Proceso')
        REQ_MIN_ALC = 2, _('Minimo de tareas alcanzado')
        COMPLETADO = 3, _('Completado')

    estado = models.IntegerField(default=Estado.PENDIENTE, choices=Estado)
    creation_user = models.ForeignKey(User, related_name='objetives', on_delete=models.CASCADE)
    creation_date = models.DateTimeField(default=timezone.now)
    modification_date = models.DateTimeField(null=True, blank=True)
    modification_user = models.ForeignKey(User, related_name='modified_objectives', on_delete=models.SET_NULL,
                                          null=True, blank=True)

    objects = models.Manager()
    DoesNotExist: type[ObjectDoesNotExist]

    def __str__(self):
        return f'{self.nombre} - {self.estado}'


class Task(models.Model):
    cabecera = models.CharField(max_length=250, null=True, blank=True)
    cuerpo = models.CharField(max_length=1000, null=True, blank=True)
    puntos = models.IntegerField(default=0)  # added points attribute
    users = models.ManyToManyField(User, through='TaskAssignment')
    objects = models.Manager()
    DoesNotExist: type[ObjectDoesNotExist]

    class Estado(models.IntegerChoices):
        INACTIVO = 0, _('Inactivo')
        ACTIVO = 1, _('Activo')

    estado = models.IntegerField(default=Estado.INACTIVO, choices=Estado)

    objective = models.ForeignKey(Objective, related_name='tasks', on_delete=models.SET_NULL, null=True, blank=True)
    creation_date = models.DateTimeField(default=timezone.now)
    modification_date = models.DateTimeField(null=True, blank=True)
    creation_user = models.ForeignKey(User, related_name='created_tasks', on_delete=models.CASCADE)
    modification_user = models.ForeignKey(User, related_name='modified_tasks', on_delete=models.SET_NULL, null=True,
                                          blank=True)

    def __str__(self):
        return f'{self.cabecera}'


class NormalTask(Task):
    objects = models.Manager()
    DoesNotExist: type[ObjectDoesNotExist]

    class Periodicidad(models.IntegerChoices):
        DIARIA = 0, _('Diaria')
        SEMANAL = 1, _('Semanal')
        MENSUAL = 2, _('Mensual')
        ANUAL = 3, _('Anual')

    periodicidad = models.IntegerField(default=0, choices=Periodicidad)

    def __str__(self):
        return f'{self.cabecera} - {self.periodicidad}'


class PunctualTask(Task):
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    ubicacion = models.CharField(max_length=250, null=True, blank=True)
    objects = models.Manager()
    DoesNotExist: type[ObjectDoesNotExist]

    def __str__(self):
        return f'{self.cabecera} - {self.fecha_inicio}'


class Event(Task):
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()  # end date for events
    limite_integrantes = models.SmallIntegerField(null=True, default=1)  # limit of participants
    numero_integrantes = models.IntegerField(null=True, default=0) # current number of users who joined the event
    ubicacion = models.CharField(max_length=250, null=True, blank=True)  # location for events
    objects = models.Manager()

    # class Estado(models.IntegerChoices):  # Overwrite of the options for estado
    #     INACTIVO = 0, _('Inactivo')
    #     EN_PREPARACION = 1, _('En Preparacion')
    #     ACTIVO = 2, _('Activo')
    #     EN_PROCESO = 3, _('En Proceso')
    #     COMPLETADO = 4, _('Completado')

    def duration(self):
        return self.fecha_fin - self.fecha_inicio

    def __str__(self):
        return f'{self.cabecera} - {self.fecha_inicio} - {self.fecha_fin}'


class TaskAssignment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assigned_tasks')
    objective = models.ForeignKey(Objective, on_delete=models.CASCADE, related_name='assigned_objective',
                                  null=True, blank=True)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='assignments')
    assignment_date = models.DateField()
    deliver_date = models.DateField(null=True, blank=True)
    completion_date = models.DateField(null=True, blank=True)
    rejection_reason = models.TextField(null=True, blank=True)
    objects = models.Manager()
    DoesNotExist: type[ObjectDoesNotExist]

    class Meta:
        unique_together = ('user', 'task',)
        constraints = [
            # Ensure rejection_reason cannot exist without completion_date
            models.CheckConstraint(
                check=Q(rejection_reason__isnull=True) | Q(completion_date__isnull=False),
                name='check_rejection_requires_completion'
            )
        ]

    def __str__(self):
        return f'{self.user.username} - {self.task.cabecera} - {self.assignment_date} - {self.deliver_date} - \
        {self.completion_date}'


class LogEntry(models.Model):
    class LevelChoices(models.IntegerChoices):
        INFO = 0, _('Info')
        ERROR = 1, _('Error')

    level = models.CharField(max_length=50, choices=LevelChoices)
    message = models.TextField()
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='custom_log_entries')
    object_type = models.CharField(max_length=100, null=True, blank=True)
    object_id = models.IntegerField(null=True, blank=True)
    action = models.CharField(max_length=100, null=True, blank=True)
    view_name = models.CharField(max_length=255, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    stack_trace = models.TextField(null=True, blank=True)

    objects = models.Manager()

    def __str__(self):
        return f"{self.level} - {self.message}"


class Proposal(models.Model):
    class StatusChoices(models.IntegerChoices):
        PENDING = 0, _('Pending')
        ACCEPTED = 1, _('Accepted')
        REJECTED = 2, _('Rejected')

    creation_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='proposals_created')
    creation_date = models.DateTimeField(auto_now_add=True)
    modification_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                          related_name='proposals_modified')
    modification_date = models.DateTimeField(null=True, blank=True)
    status = models.IntegerField(choices=StatusChoices, default=StatusChoices.PENDING)
    reason = models.TextField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    objects = models.Manager()
    DoesNotExist: type[ObjectDoesNotExist]

    def __str__(self):
        return f"Proposal {self.id} - {self.get_status_display()}"


class UserProfileProposal(models.Model):
    proposal = models.ForeignKey(
        Proposal,
        on_delete=models.CASCADE,
        related_name='userprofile_proposals',
        null=False
    )
    user_profile = models.ForeignKey(
        UserProfile,
        on_delete=models.SET_NULL,
        related_name='proposals',
        null=True,
        blank=True
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_profile_proposals', null=False)
    nombre = models.CharField(max_length=50, blank=True, null=True)
    apellidos = models.CharField(max_length=50, blank=True, null=True)
    dni_nie_pasaporte = models.CharField(max_length=9, blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    profile_picture = ResizedImageField(
        upload_to=f'images/user_images/',
        blank=True, null=True
    )
    hogar = models.IntegerField(
        default=0,
        choices=UserProfile.Hogar
    )
    tipo = models.IntegerField(
        default=0,
        choices=UserProfile.Tipo
    )

    objects = models.Manager()
    DoesNotExist: type[ObjectDoesNotExist]

    def __str__(self):
        if self.user_profile:
            return f'UserProfileProposal for UserProfile {self.user_profile.id}'
        return f'UserProfileProposal for new UserProfile'

    class Meta:
        verbose_name = 'User Profile Proposal'
        verbose_name_plural = 'User Profile Proposals'
