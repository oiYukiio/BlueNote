from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('add-task/', views.add_task, name='add_task'),
    path(
        'complete-task/<int:task_id>/',
        views.complete_task,
        name='complete_task'
    ),
    path(
        'delete-task/<int:task_id>/',
        views.delete_task,
        name='delete_task'
    ),

    path('add-note/', views.add_note, name='add_note'),
    path(
        'delete-note/<int:note_id>/',
        views.delete_note,
        name='delete_note'
    ),

    path('profile/', views.profile_view, name='profile'),

    path('calendar/', views.calendar_view, name='calendar'),
    path('add-event/', views.add_event, name='add_event'),
    path(
        'delete-event/<int:event_id>/',
        views.delete_event,
        name='delete_event'
    ),

    path('analytics/', views.analytics_view, name='analytics'),

    path('notifications/', views.notifications_view, name='notifications'),

    path(
        'notifications/<int:notification_id>/read/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),

    path(
        'notifications/read-all/',
        views.mark_all_notifications_read,
        name='mark_all_notifications_read'
    ),

    path(
        'notifications/<int:notification_id>/delete/',
        views.delete_notification,
        name='delete_notification'
    ),

    path(
        'notifications/delete-all/',
        views.delete_all_notifications,
        name='delete_all_notifications'
    ),

    path(
        'api/notifications/count/',
        views.notification_count_api,
        name='notification_count_api'
    ),
]