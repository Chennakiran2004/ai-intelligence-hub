from django.urls import path

from .views import NotificationListView, NotificationReadView, NotificationMarkAllReadView, UnreadNotificationListView

urlpatterns = [
    path("", NotificationListView.as_view(), name="notification-list"),
    path("unread/", UnreadNotificationListView.as_view(), name="notification-unread"),
    path("mark-all-read/", NotificationMarkAllReadView.as_view(), name="notification-mark-all-read"),
    path("<int:pk>/read/", NotificationReadView.as_view(), name="notification-read"),
]
