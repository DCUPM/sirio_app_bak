from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser
)


class User(AbstractBaseUser)
    email       = models.EmailField(max_length=255, unique=True)
    # username    = models.CharField(max_length=255, blank=True, null=True)
    active      = models.BooleanField(default=True)
    staff       = models.BooleanField(default=False)
    admin       = models.BooleanField(default=False)
    timestamp   = models.DateTimeField(auto_now_add=True)
    # confirm     = models.BooleanField(default=False)
    # confirm_date    = models.DateTimeField(default=False)

    USERNAME_FIELD = 'email' # Acts as username
    # USERNAME_FIELD and password are required by default
    REQUIRED_FIELDS = [] # ['username'] #python3 manage.py createsuperuser

    def __str__(self):
        return self.email

    def get_full_name(self):
        return self.email

    def get_short_name(self):
        return self.email

    @property
    def is_active(self):
        return self.active
    @property
    def is_staff(self):
        return self.staff
    @property
    def is_admin(self):
        return self.admin

class Profile(models.Model)
    user    = models.OneToOneField(User)
    # Extra user data