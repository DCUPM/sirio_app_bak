from django.contrib import admin
from user_app.models import UserProfile, NormalTask, PunctualTask, Event, TaskAssignment, Objective, Overseer

# Register your models here.
admin.site.register(UserProfile)
admin.site.register(NormalTask)
admin.site.register(PunctualTask)
admin.site.register(Event)
admin.site.register(TaskAssignment)
admin.site.register(Objective)
admin.site.register(Overseer)
