
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Event, Notification


@receiver(post_save, sender=Event)
def create_event_notification(sender, instance, created, **kwargs):
    if not created:
        return

    user = getattr(instance, 'user', None)

    if not user:
        return

    event_title = getattr(instance, 'title', 'Новое событие')

    Notification.objects.get_or_create(
        user=user,
        dedupe_key=f'event-{instance.pk}-created',
        defaults={
            'title': 'Новое событие создано',
            'message': f'В вашем календаре появилось событие: {event_title}.',
            'notification_type': 'event',
        }
    )
