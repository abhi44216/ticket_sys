from django import forms
from django.contrib.auth.forms import UserCreationForm
from accounts.models import User

class AgentCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'agent'
        if commit:
            user.save()
        return user
