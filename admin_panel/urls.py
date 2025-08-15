from django.urls import path
from .views import (
    dashboard_view,
    create_agent_view,
    assign_ticket_view,
    manage_users_view,
)

urlpatterns = [
    path('dashboard/', dashboard_view, name='admin_dashboard'),
    path('agents/create/', create_agent_view, name='create_agent'),
    path('tickets/assign/', assign_ticket_view, name='assign_ticket'),
    path('manage-users/', manage_users_view, name='manage_users'),
]
