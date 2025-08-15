from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=User.ROLE_CHOICES)

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'password1', 'password2']

    def clean_role(self):
        role = self.cleaned_data['role']
        if role == 'admin' and User.objects.filter(role='admin').exists():
            raise forms.ValidationError('An admin already exists.')
        return role

class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Email or Username')
    password = forms.CharField(widget=forms.PasswordInput)