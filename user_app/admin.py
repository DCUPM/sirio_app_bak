from django.contrib import admin
from user_app.models import UserProfile, Tasks

# Register your models here.
admin.site.register(UserProfile)
admin.site.register(Tasks)
