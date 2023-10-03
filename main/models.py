from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser, BaseUserManager
)
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, nombre=None, apellidos=None,
                    dni_nie_pasaporte=None, fecha_nacimiento=None, hogar=None, tipo=None,
                    is_staff=False, is_admin=False):
        if not email:
            raise ValueError("User must have email")
        if not password:
            raise ValueError("User must have password")

        # Set default values for optional fields if they are not provided
        nombre = nombre or ''
        apellidos = apellidos or ''
        dni_nie_pasaporte = dni_nie_pasaporte or ''
        fecha_nacimiento = fecha_nacimiento or None
        hogar = hogar or 0
        tipo = tipo or 0

        user_obj = self.model(
            email=self.normalize_email(email),
            nombre=nombre,
            apellidos=apellidos,
            dni_nie_pasaporte=dni_nie_pasaporte,
            fecha_nacimiento=fecha_nacimiento,
            hogar=hogar,
            tipo=tipo,
        )
        user_obj.set_password(password)  # Change user password
        user_obj.staff = is_staff
        user_obj.admin = is_admin
        user_obj.save(using=self.db)
        return user_obj

    def create_staff(self, email, password=None):
        staff_obj = self.create_user(
            email,
            password,
            is_staff=True,
        )
        return staff_obj

    def create_superuser(self, email, password=None):
        superuser_obj = self.create_user(
            email,
            password,
            is_staff=True,
            is_admin=True,
        )
        return superuser_obj


class User(AbstractBaseUser):
    email = models.EmailField(max_length=255, unique=True)
    # username = models.CharField(max_length=255, blank=True, null=True)
    active = models.BooleanField(default=True)
    staff = models.BooleanField(default=False)
    admin = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)
    # confirm = models.BooleanField(default=False)
    # confirm_date = models.DateTimeField(default=False)

    # User data
    nombre = models.CharField(max_length=50, blank=True, null=True)
    apellidos = models.CharField(max_length=50, blank=True, null=True)
    dni_nie_pasaporte = models.CharField(max_length=9, blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)

    class Hogar(models.IntegerChoices):
        PILI = 0, _('Pili Bergé')
        MECHU = 1, _('Mechu Herrero')

    hogar = models.IntegerField(default=0, choices=Hogar.choices)

    class Tipo(models.IntegerChoices):
        NNA = 0, _('NNA')
        TUTOR = 1, _('Tutor')

    tipo = models.IntegerField(default=0, choices=Tipo.choices)

    USERNAME_FIELD = 'email'  # Acts as username
    # USERNAME_FIELD and password are required by default
    REQUIRED_FIELDS = []  # ['username'] #python3 manage.py createsuperuser

    objects = UserManager()

    def __str__(self):
        return self.email

    def get_full_name(self):
        return str(self.nombre) + str(self.apellidos)

    def get_short_name(self):
        return self.nombre

    def set_email(self, email):
        self.email = email

    @staticmethod
    def has_perm(perm, obj=None):
        return True

    @staticmethod
    def has_module_perms(app_label):
        return True

    @property
    def is_active(self):
        return self.active

    @property
    def is_staff(self):
        return self.staff

    @property
    def is_admin(self):
        return self.admin


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    # Extra user data
