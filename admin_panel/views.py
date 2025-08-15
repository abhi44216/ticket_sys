from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from tickets.models import Ticket
from accounts.models import User
from .forms import AgentCreationForm

def admin_required(view_func):
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'admin':
            messages.error(request, 'Access denied.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped

@login_required
@admin_required
def dashboard_view(request):
    status_filter = request.GET.get('status', 'all')
    tickets = Ticket.objects.all().order_by('-created_at')
    if status_filter in ['open', 'inprogress', 'closed']:
        tickets = tickets.filter(status=status_filter)
    return render(request, 'admin_panel/dashboard.html', {
        'tickets': tickets,
        'current_status': status_filter,
    })

@login_required
@admin_required
def create_agent_view(request):
    if request.method == 'POST':
        form = AgentCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Agent account created successfully.')
            return redirect('admin_dashboard')
    else:
        form = AgentCreationForm()
    return render(request, 'admin_panel/create_agent.html', {'form': form})

@login_required
@admin_required
def assign_ticket_view(request):
    # Fetch and partition tickets
    all_tickets         = Ticket.objects.all().order_by('-created_at')
    open_tickets        = all_tickets.filter(status='open')
    inprogress_tickets  = all_tickets.filter(status='inprogress')
    closed_tickets      = all_tickets.filter(status='closed')
    agents              = User.objects.filter(role='agent')

    if request.method == 'POST':
        ticket    = get_object_or_404(Ticket, pk=request.POST.get('ticket_id'))
        agent_id  = request.POST.get('agent')
        if agent_id:
            agent = get_object_or_404(User, pk=agent_id)
            ticket.assigned_to = agent
            ticket.assigned_at = timezone.now()
            messages.success(request, f"Ticket '{ticket.title}' assigned to {agent.username}.")
        else:
            ticket.assigned_to = None
            ticket.assigned_at = None
            messages.success(request, f"Ticket '{ticket.title}' has been unassigned.")
        ticket.save()
        return redirect('assign_ticket')

    return render(request, 'admin_panel/assign_ticket.html', {
        'open_tickets': open_tickets,
        'inprogress_tickets': inprogress_tickets,
        'closed_tickets': closed_tickets,
        'agents': agents,
    })

@login_required
@admin_required
def manage_users_view(request):
    agents    = User.objects.filter(role='agent')
    customers = User.objects.filter(role='customer')

    if request.method == 'POST':
        user = get_object_or_404(User, pk=request.POST.get('user_id'))
        role = user.role
        user.delete()
        messages.success(request, f"{role.capitalize()} '{user.username}' has been removed.")
        return redirect('manage_users')

    return render(request, 'admin_panel/manage_users.html', {
        'agents': agents,
        'customers': customers,
    })
