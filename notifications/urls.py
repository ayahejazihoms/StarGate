# notifications/urls.py

from django.urls import path
from .views import GroupedNotificationsView ,RegisterDeviceView , SendNotificationView

urlpatterns = [
    path('grouped/', GroupedNotificationsView.as_view(), name='grouped-notifications'),
     path('devices/register/', RegisterDeviceView.as_view(), name='register-device'), 
     path('send-notification/', SendNotificationView.as_view(), name='send_notification')

]
