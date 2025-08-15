from django import forms
from tickets.models import Ticket

class CustomerTicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['title', 'details']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ticket title'
            }),
            'details': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe your issue',
                'rows': 4
            }),
        }