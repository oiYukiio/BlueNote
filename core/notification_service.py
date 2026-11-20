from datetime import timedelta
from django.utils import timezone

from .models import Task, Notification


def generate_task_notifications(user):
    today = timezone.localdate()
    upcoming_limit = today + timedelta(days=3)

    tasks = Task.objects.filter(
        user=user,
        completed=False,
        deadline__isnull=False
    )

    for task in tasks:

        if task.deadline < today:
            Notification.objects.get_or_create(
                user=user,
                dedupe_key=f'task-{task.id}-overdue-{task.deadline}',
                defaults={
                    'title': 'Просроченная задача',
                    'message': (
                        f'Задача «{task.title}» просрочена. '
                        f'Срок выполнения: {task.deadline:%d.%m.%Y}.'
                    ),
                    'notification_type': 'overdue',
                }
            )

        elif today <= task.deadline <= upcoming_limit:
            Notification.objects.get_or_create(
                user=user,
                dedupe_key=f'task-{task.id}-deadline-{task.deadline}',
                defaults={
                    'title': 'Приближается дедлайн',
                    'message': (
                        f'Не забудь выполнить задачу «{task.title}». '
                        f'Срок: {task.deadline:%d.%m.%Y}.'
                    ),
                    'notification_type': 'deadline',
                }
            )