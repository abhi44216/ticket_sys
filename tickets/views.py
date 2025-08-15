from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Notification
from django.urls import reverse 

@login_required
def notification_redirect(request, pk):
    notif = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notif.is_read = True
    notif.save()

    # Depending on role, send to the right page
    ticket_id = notif.ticket.id
    if request.user.role == 'agent':
        return redirect('agent_ticket_detail', pk=ticket_id)
    else:
        # for customers, redirect back to dashboard with ticket-modal param
        return redirect(f"{reverse('customer_dashboard')}?open_ticket={ticket_id}")