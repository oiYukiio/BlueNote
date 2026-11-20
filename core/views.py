from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_POST
from django.utils import timezone

from .models import Task, Note, Event, Notification
from .forms import RegisterForm, ProfileForm
from .notification_service import generate_task_notifications
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = RegisterForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('home')

    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = AuthenticationForm(request, data=request.POST or None)

    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('home')

    return render(request, 'login.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home(request):
    generate_task_notifications(request.user)

    tasks = Task.objects.filter(user=request.user)
    notes = Note.objects.filter(user=request.user)

    search_query = request.GET.get('q', '').strip()
    status = request.GET.get('status', 'all')
    priority = request.GET.get('priority', 'all')

    if search_query:
        tasks = tasks.filter(title__icontains=search_query)

    if status == 'completed':
        tasks = tasks.filter(completed=True)
    elif status == 'pending':
        tasks = tasks.filter(completed=False)

    if priority in ['low', 'medium', 'high']:
        tasks = tasks.filter(priority=priority)

    all_tasks = Task.objects.filter(user=request.user)

    total_tasks = all_tasks.count()
    completed_tasks = all_tasks.filter(completed=True).count()

    context = {
        'tasks': tasks,
        'notes': notes,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': total_tasks - completed_tasks,
        'search_query': search_query,
        'selected_status': status,
        'selected_priority': priority,
    }

    return render(request, 'index.html', context)


@login_required
@require_POST
def add_task(request):
    title = request.POST.get('title', '').strip()
    description = request.POST.get('description', '').strip()
    priority = request.POST.get('priority', 'medium')
    category = request.POST.get('category', 'other')
    deadline = request.POST.get('deadline') or None

    if (
        title
        and priority in ['low', 'medium', 'high']
        and category in ['study', 'work', 'personal', 'other']
    ):
        Task.objects.create(
            user=request.user,
            title=title,
            description=description,
            priority=priority,
            category=category,
            deadline=deadline
        )

        generate_task_notifications(request.user)

    return redirect('home')


@login_required
@require_POST
def complete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.completed = not task.completed
    task.save(update_fields=['completed'])

    return redirect('home')


@login_required
@require_POST
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()

    return redirect('home')


@login_required
@require_POST
def add_note(request):
    title = request.POST.get('title', '').strip()
    content = request.POST.get('content', '').strip()

    if title and content:
        Note.objects.create(
            user=request.user,
            title=title,
            content=content
        )

    return redirect('home')


@login_required
@require_POST
def delete_note(request, note_id):
    note = get_object_or_404(Note, id=note_id, user=request.user)
    note.delete()

    return redirect('home')


@login_required
def profile_view(request):
    form = ProfileForm(request.POST or None, instance=request.user)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('profile')

    return render(request, 'profile.html', {'form': form})


@login_required
def calendar_view(request):
    today = timezone.localdate()

    events = Event.objects.filter(
        user=request.user
    ).order_by('date', 'time')

    upcoming_events = events.filter(date__gte=today)

    return render(request, 'calendar.html', {
        'events': events,
        'upcoming_events': upcoming_events,
        'today': today,
    })


@login_required
@require_POST
def add_event(request):
    title = request.POST.get('title', '').strip()
    description = request.POST.get('description', '').strip()
    date = request.POST.get('date', '').strip()
    time = request.POST.get('time', '').strip()

    if title and date and time:
        try:
            event = Event.objects.create(
                user=request.user,
                title=title,
                description=description,
                date=date,
                time=time
            )

            Notification.objects.get_or_create(
                user=request.user,
                dedupe_key=f'event-{event.id}',
                defaults={
                    'title': 'Новое событие',
                    'message': f'Добавлено событие «{event.title}».',
                    'notification_type': 'event',
                }
            )

        except (ValueError, TypeError):
            pass

    return redirect('calendar')


@login_required
@require_POST
def delete_event(request, event_id):
    event = get_object_or_404(
        Event,
        id=event_id,
        user=request.user
    )
    event.delete()

    return redirect('calendar')


@login_required
def analytics_view(request):
    tasks = Task.objects.filter(user=request.user)

    total_tasks = tasks.count()
    completed_tasks = tasks.filter(completed=True).count()
    pending_tasks = tasks.filter(completed=False).count()

    completion_rate = (
        round(completed_tasks / total_tasks * 100)
        if total_tasks else 0
    )

    categories = []

    for value, label in Task.CATEGORY_CHOICES:
        count = tasks.filter(category=value).count()

        categories.append({
            'name': label,
            'count': count,
            'percentage': round(count / total_tasks * 100)
            if total_tasks else 0,
        })

    priorities = []

    for value, label in Task.PRIORITY_CHOICES:
        count = tasks.filter(priority=value).count()

        priorities.append({
            'name': label,
            'count': count,
            'percentage': round(count / total_tasks * 100)
            if total_tasks else 0,
        })

    recent_tasks = tasks.order_by('-created_at')[:5]

    context = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'completion_rate': completion_rate,
        'categories': categories,
        'priorities': priorities,
        'recent_tasks': recent_tasks,
    }

    return render(request, 'analytics.html', context)


# NOTIFICATIONS

@login_required
def notifications_view(request):
    generate_task_notifications(request.user)

    notifications = Notification.objects.filter(user=request.user)

    unread_count = notifications.filter(is_read=False).count()

    return render(request, 'notifications.html', {
        'notifications': notifications,
        'unread_count': unread_count,
    })


@login_required
@require_POST
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user
    )

    notification.is_read = True
    notification.save(update_fields=['is_read'])

    return redirect('notifications')


@login_required
@require_POST
def mark_all_notifications_read(request):
    Notification.objects.filter(
        user=request.user,
        is_read=False
    ).update(is_read=True)

    return redirect('notifications')


@login_required
@require_POST
def delete_notification(request, notification_id):
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user
    )
    notification.delete()

    return redirect('notifications')


@login_required
@require_POST
def delete_all_notifications(request):
    Notification.objects.filter(user=request.user).delete()

    return redirect('notifications')



@login_required
def notification_count_api(request):
    count = Notification.objects.filter(
        user=request.user,
        is_read=False
    ).count()

    return JsonResponse({
        'count': count
    })