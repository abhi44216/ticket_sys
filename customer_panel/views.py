# customer_panel/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import CustomerTicketForm
from tickets.models import Ticket, Comment, Notification        # ← import Notification
from tickets.forms import CommentForm

@login_required
def dashboard_view(request):
    # Fetch all tickets created by this customer
    user_tickets = Ticket.objects.filter(created_by=request.user).order_by('-created_at')

    # Prepare status blocks (unchanged)…
    open_qs   = user_tickets.filter(status='open')
    inprog_qs = user_tickets.filter(status='inprogress')
    closed_qs = user_tickets.filter(status='closed')
    status_blocks = [
        {'status': 'open',       'label': 'Open',        'qs': open_qs,   'color': 'success'},
        {'status': 'inprogress', 'label': 'In Progress', 'qs': inprog_qs, 'color': 'warning'},
        {'status': 'closed',     'label': 'Closed',      'qs': closed_qs, 'color': 'danger'},
    ]

    # Handle new comment submissions
    if request.method == 'POST' and 'content' in request.POST:
        ticket_id = request.POST.get('ticket_id')
        ticket = get_object_or_404(Ticket, pk=ticket_id, created_by=request.user)
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.ticket = ticket
            comment.author = request.user
            comment.save()

            # ←—— INSERT NOTIFICATION LOGIC HERE ——
            if ticket.assigned_to:
                Notification.objects.create(
                    recipient=ticket.assigned_to,
                    ticket=ticket,
                    comment=comment
                )
            # ————————————————————————————————

            return redirect('customer_dashboard')
        else:
            messages.error(request, "Could not post your message. Please try again.")

    # Blank form for posting replies in any ticket modal
    comment_form = CommentForm()

    return render(request, 'customer_panel/dashboard.html', {
        'status_blocks': status_blocks,
        'tickets':       user_tickets,
        'comment_form':  comment_form,
    })



@login_required
def new_ticket_view(request):
    if request.method == 'POST':
        form = CustomerTicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.created_by = request.user
            ticket.status = 'open'
            ticket.save()
            messages.success(request, "Your ticket has been submitted.")
            return redirect('customer_dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomerTicketForm()

    return render(request, 'customer_panel/new_ticket.html', {
        'form': form,
    })
