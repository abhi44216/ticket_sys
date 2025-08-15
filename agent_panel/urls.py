from django.urls import path
from .views import (
    dashboard_view,
    tickets_list_view,
    ticket_detail_view,
)

urlpatterns = [
    path('dashboard/', dashboard_view, name='agent_dashboard'),
    path('tickets/', tickets_list_view, name='agent_tickets'),
    path('tickets/<int:pk>/', ticket_detail_view, name='agent_ticket_detail'),
]
