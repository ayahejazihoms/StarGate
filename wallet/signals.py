from django.db.models.signals import post_save
from django.dispatch import receiver
from users.models import User
from wallet.models import Wallet

@receiver(post_save, sender=User)
def create_user_wallet(sender, instance, created, **kwargs):
    if created:
        Wallet.objects.create(user=instance)


from django.db.models.signals import post_save
from django.dispatch import receiver
from wallet.models import WalletTransaction
from notifications.models import Notification

@receiver(post_save, sender=WalletTransaction)
def notify_wallet_topup(sender, instance, created, **kwargs):
    if created and instance.type == 'topup':
        Notification.objects.create(
            user=instance.user,
            title="تم شحن المحفظة",
            message=f"تم شحن محفظتك بمبلغ {instance.amount} ريال.",
            type="payment"
        )
