from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .forms import TicketStatusForm
from tickets.models import Ticket, Comment, Notification
from tickets.forms import CommentForm

def agent_required(view_func):
    """
    Decorator to ensure the user is an authenticated agent.
    """
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or getattr(request.user, 'role', None) != 'agent':
            messages.error(request, 'Access denied.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped

@login_required
@agent_required
def dashboard_view(request):
    status_filter = request.GET.get('status', 'all')
    tickets = Ticket.objects.filter(assigned_to=request.user).order_by('-assigned_at')

    if status_filter in ['open', 'inprogress', 'closed']:
        tickets = tickets.filter(status=status_filter)

    # Handle inline status updates from dashboard cards/table
    if request.method == 'POST' and 'ticket_id' in request.POST:
        ticket = get_object_or_404(
            Ticket,
            pk=request.POST['ticket_id'],
            assigned_to=request.user
        )
        form = TicketStatusForm(request.POST, instance=ticket, prefix=str(ticket.id))
        if form.is_valid():
            updated = form.save(commit=False)
            # Set timestamps appropriately
            if updated.status == 'closed' and not ticket.closed_at:
                updated.closed_at = timezone.now()
                updated.closed_by = request.user
            elif updated.status != 'closed':
                updated.closed_at = None
                updated.closed_by = None
            updated.save()
            messages.success(
                request,
                f"Status for “{ticket.title}” updated to {ticket.get_status_display()}."
            )
        else:
            messages.error(request, "Could not update status. Please try again.")
        return redirect('agent_dashboard')

    # Build (ticket, form) pairs for listing
    ticket_forms = []
    for t in tickets:
        form = TicketStatusForm(
            initial={'status': t.status},
            prefix=str(t.id)
        )
        ticket_forms.append((t, form))

    # Prepare modal lists (all assigned tickets, regardless of filter)
    all_assigned = Ticket.objects.filter(assigned_to=request.user)
    open_list = [
        (t, TicketStatusForm(initial={'status': t.status}, prefix=str(t.id)))
        for t in all_assigned if t.status == 'open'
    ]
    inprogress_list = [
        (t, TicketStatusForm(initial={'status': t.status}, prefix=str(t.id)))
        for t in all_assigned if t.status == 'inprogress'
    ]
    closed_list = [
        (t, TicketStatusForm(initial={'status': t.status}, prefix=str(t.id)))
        for t in all_assigned if t.status == 'closed'
    ]

    return render(request, 'agent_panel/dashboard.html', {
        'ticket_forms':    ticket_forms,
        'open_list':       open_list,
        'inprogress_list': inprogress_list,
        'closed_list':     closed_list,
        'current_status':  status_filter,
    })


@login_required
@agent_required
def tickets_list_view(request):
    """
    Card‐style list of all tickets assigned to this agent.
    """
    tickets = Ticket.objects.filter(assigned_to=request.user).order_by('-created_at')
    return render(request, 'agent_panel/tickets.html', {
        'tickets': tickets,
    })


@login_required
@agent_required
def ticket_detail_view(request, pk):
    """
    Detail page for a single ticket, with inline status‐update form and comment form.
    """
    ticket = get_object_or_404(Ticket, pk=pk, assigned_to=request.user)
    status_form = None
    comment_form = None

    # 1️⃣ Status‐update POST
    if request.method == 'POST' and 'status' in request.POST:
        status_form = TicketStatusForm(request.POST, instance=ticket)
        if status_form.is_valid():
            updated = status_form.save(commit=False)
            if updated.status == 'closed' and not ticket.closed_at:
                updated.closed_at = timezone.now()
                updated.closed_by = request.user
            elif updated.status != 'closed':
                updated.closed_at = None
                updated.closed_by = None
            updated.save()
            messages.success(
                request,
                f"Status for '{ticket.title}' updated to {ticket.get_status_display()}."
            )
            return redirect('agent_ticket_detail', pk=pk)
        else:
            messages.error(request, 'Could not update status. Please try again.')

    # 2️⃣ Comment‐POST
    elif request.method == 'POST' and 'content' in request.POST:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.ticket = ticket
            comment.author = request.user
            comment.save()

            # ——— Notification logic ———
            Notification.objects.create(
                recipient=ticket.created_by,
                ticket=ticket,
                comment=comment
            )
            # ————————————————————————

            return redirect('agent_ticket_detail', pk=pk)
        else:
            messages.error(request, 'Could not post your message. Please try again.')

    # Instantiate blank forms on GET or fallback
    if not status_form:
        status_form = TicketStatusForm(instance=ticket)
    if not comment_form:
        comment_form = CommentForm()

    comments = ticket.comments.select_related('author')

    return render(request, 'agent_panel/ticket_detail.html', {
        'ticket':       ticket,
        'form':         status_form,
        'comments':     comments,
        'comment_form': comment_form,
    })
