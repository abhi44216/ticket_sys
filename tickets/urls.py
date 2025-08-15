# tickets/urls.py
from django.urls import path
from .views import notification_redirect

urlpatterns = [
    # … your other notification‐unrelated patterns …
    path('notify/<int:pk>/', notification_redirect, name='notification_redirect'),
]
