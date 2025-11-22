# notifications/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from .models import Notification, Device
from .serializers import NotificationSerializer
from .utils import send_push_notification_v1 as send_push_notification


# ✅ عرض الإشعارات حسب اليوم والأمس
class GroupedNotificationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        yesterday_start = today_start - timedelta(days=1)

        today_notifications = Notification.objects.filter(
            user=user, created_at__gte=today_start
        ).order_by('-created_at')

        yesterday_notifications = Notification.objects.filter(
            user=user, created_at__gte=yesterday_start, created_at__lt=today_start
        ).order_by('-created_at')

        return Response({
            "today": NotificationSerializer(today_notifications, many=True).data,
            "yesterday": NotificationSerializer(yesterday_notifications, many=True).data
        })


# ✅ تسجيل جهاز المستخدم
class RegisterDeviceView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        token = request.data.get('token')
        platform = request.data.get('platform')

        if not token or not platform:
            return Response({"detail": "الرمز والمنصة مطلوبان."}, status=status.HTTP_400_BAD_REQUEST)

        Device.objects.update_or_create(
            user=request.user,
            defaults={'token': token, 'platform': platform}
        )

        return Response({"detail": "تم حفظ رمز الجهاز بنجاح."}, status=status.HTTP_200_OK)


# ✅ إرسال إشعار إلى جهاز واحد أو جميع أجهزة المستخدم
class SendNotificationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        token = request.data.get('token')  # اختياري
        title = request.data.get('title', 'عنوان افتراضي')
        body = request.data.get('body', 'محتوى افتراضي')

        if token:
            result = send_push_notification(token, title, body)
            return Response(result)
        else:
            devices = Device.objects.filter(user=request.user)
            if not devices.exists():
                return Response({'detail': 'لا توجد أجهزة مسجلة لهذا المستخدم.'}, status=404)

            results = []
            for device in devices:
                res = send_push_notification(device.token, title, body)
                results.append(res)

            return Response({'detail': 'تم إرسال الإشعارات.', 'results': results})
