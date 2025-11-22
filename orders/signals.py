from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from users.models import User
from orders.models import DeliveryCompany, Order, OrderTracking

# إنشاء شركة توصيل تلقائيًا عند تسجيل مستخدم جديد من نوع "delivery"
@receiver(post_save, sender=User)
def create_delivery_company(sender, instance, created, **kwargs):
    if created and instance.account_type == 'delivery':
        DeliveryCompany.objects.create(
            name=instance.full_name or instance.username,
            user=instance,
            phone=instance.phone_number,
            email=instance.email
        )

# إنشاء سجل تتبع تلقائيًا عند تغيير حالة الطلب
@receiver(post_save, sender=Order)
def create_tracking_event(sender, instance, created, **kwargs):
    if not created:
        last_event = instance.tracking_events.order_by('-timestamp').first()
        if last_event and last_event.status == instance.status:
            return  # لا تكرر نفس الحالة

        OrderTracking.objects.create(
            order=instance,
            status=instance.status,
            location="جارٍ التحديث من شركة الشحن",
            timestamp=timezone.now()
        )

from django.db.models.signals import post_save
from django.dispatch import receiver
from orders.models import Order
from notifications.models import Notification

@receiver(post_save, sender=Order)
def notify_order_created(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            user=instance.user,
            title="تم تأكيد الطلب",
            message=f"تم تأكيد طلبك رقم {instance.id} بنجاح.",
            type="order"
        )


@receiver(post_save, sender=Order)
def notify_order_confirmed(sender, instance, created, **kwargs):
    if created and instance.status == 'confirmed':
        Notification.objects.create(
            user=instance.user,
            title="Order Confirmed",
            message="Congratulations! Your order has been successfully placed.",
            type="order"
        )
@receiver(post_save, sender=Order)
def notify_order_updated(sender, instance, created, **kwargs):
    if not created and instance.status == 'updated':
        Notification.objects.create(
            user=instance.user,
            title="Order Updated",
            message="We have successfully updated your delivery details.",
            type="order"
        )
