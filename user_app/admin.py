from django.contrib import admin
from user_app.models import UserProfile, Task, Event

# Register your models here.
admin.site.register(UserProfile)
admin.site.register(Task)
admin.site.register(Event)
