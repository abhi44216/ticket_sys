from django.urls import path
from .views import dashboard_view, new_ticket_view

urlpatterns = [
    path('dashboard/', dashboard_view, name='customer_dashboard'),
    path('new-ticket/', new_ticket_view, name='customer_new_ticket'),
]
