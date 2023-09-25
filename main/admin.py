from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from .forms import UserAdminCreationForm, UserAdminChangeForm

User = get_user_model()


class UserAdmin(admin.ModelAdmin):
    # The forms to add and change user instances
    form = UserAdminChangeForm  # update view
    add_form = UserAdminCreationForm  # create view
    # The fields to be used in displaying the User model.
    # These override the definitions of the base UserAdmin
    # that references specific fields on auth.User.
    list_display = ('email', 'admin', 'staff', 'active',)
    list_filter = ('admin', 'staff', 'active',)
    fieldsets = (
        (None, {'fields': ('email', 'password',)}),
        ('Personal info', {'fields': ('nombre', 'apellidos', 'dni_nie_pasaporte',
                                      'fecha_nacimiento', 'hogar', 'tipo',)}),
        ('Permissions', {'fields': ('admin', 'staff', 'active',)}),
    )
    # add_fieldsets is no a standard ModelAdmin attribute. UserAdmin
    # overrides get_fieldsets to use this attribute when creating a user.
    add_fieldsets = (
        None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2',),
        },
    )
    search_fields = ('email',)
    ordering = ('email',)
    filter_horizontal = ()


admin.site.register(User, UserAdmin)
admin.site.unregister(Group)
