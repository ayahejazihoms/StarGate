from rest_framework import serializers
from .models import Notification
from django.utils.timesince import timesince
from django.utils import timezone

class NotificationSerializer(serializers.ModelSerializer):
    time_ago = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = ['id', 'title', 'message', 'type', 'is_read', 'created_at', 'time_ago']

    def get_time_ago(self, obj):
        now = timezone.now()
        return timesince(obj.created_at, now) + " ago"
