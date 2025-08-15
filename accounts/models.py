from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('customer', 'Customer'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def save(self, *args, **kwargs):
        from django.core.exceptions import ValidationError
        if self.role == 'admin' and User.objects.filter(role='admin').exclude(pk=self.pk).exists():
            raise ValidationError("Only one admin account is allowed.")
        super().save(*args, **kwargs)
