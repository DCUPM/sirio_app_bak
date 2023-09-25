from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import ReadOnlyPasswordHashField
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()


# Create your forms here.

class NewUserForm(UserCreationForm):
    email1 = forms.EmailField(required=True)
    email2 = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("nombre", "apellidos", "dni_nie_pasaporte", "email1", "email2", "password1", "password2",
                  "fecha_nacimiento", "hogar", "tipo")
        labels = {"nombre": "Nombre", "apellidos": "Apellidos", "dni_nie_pasaporte": "DNI/NIE/Pasaporte",
                  "email1": "Email", "email2": "Confirmar email",
                  "password1": "Contraseña", "password2": "Confirmar contraseña",
                  "fecha_nacimiento": "Fecha de nacimiento", "hogar": "Hogar", "tipo": "Tipo"}

    def save(self, commit=True):
        user = super(NewUserForm, self).save(commit=False)
        user.email = self.cleaned_data['email1']
        if commit:
            user.save()
        return user


class UserAdminCreationForm(forms.ModelForm):
    # A form for creating new users. Includes all required fields, plus a repeated password
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Password confirmation', widget=forms.PasswordInput)
    email1 = forms.CharField(label='Email', widget=forms.EmailInput)
    email2 = forms.CharField(label='Confirmar email', widget=forms.EmailInput)

    class Meta:
        model = User
        fields = ('email1', 'email2')

    def clean_password2(self):
        # Check that the two password entries match
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match")
        return password2

    def clean_email2(self):
        # Check that the two emails entries match
        email1 = self.cleaned_data.get('email1')
        email2 = self.cleaned_data.get('email2')
        if email1 and email2 and email1 != email2:
            raise forms.ValidationError("Emails don't match")
        return email2

    def save(self, commit=True):
        # Save the provided password in hashed format
        user = super(UserAdminCreationForm, self).save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        user.set_email(self.cleaned_data['email1'])
        if commit:
            user.save()
        return user


class UserAdminChangeForm(forms.ModelForm):
    # A form for updating users. Includes all the fields on the user, but replaces the password with the admin's
    # password hash field.
    password = ReadOnlyPasswordHashField

    class Meta:
        model = User
        fields = ("nombre", "apellidos", "dni_nie_pasaporte", "email", "password", "fecha_nacimiento", "hogar", "tipo",
                  "admin", "staff", "active", )
        labels = {"nombre": "Nombre", "apellidos": "Apellidos", "dni_nie_pasaporte": "DNI/NIE/Pasaporte",
                  "email": "Email", "password": "Contraseña", "fecha_nacimiento": "Fecha de nacimiento",
                  "hogar": "Hogar", "tipo": "Tipo", }

    def clean_password(self):
        # Regardless of what the user provides, return the initial value.
        # This is done here, rather than on the field, because the field
        # does not have access to the initial value
        return self.initial['password']
