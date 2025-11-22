# users/models.py

from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models

class User(AbstractUser):
    full_name = models.CharField(max_length=100)
    date_of_birth = models.DateField(null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    profile_image = models.ImageField(upload_to='profile_images/', null=True, blank=True)
    fingerprint_enabled = models.BooleanField(default=False)

    gender = models.CharField(
        max_length=10,
        choices=[
            ('male', 'Male'),
            ('female', 'Female'),
            ('other', 'Other'),
        ],
        blank=True
    )

    language = models.CharField(max_length=10, default='en')

    account_type = models.CharField(
        max_length=20,
        choices=[
            ('shopper', 'Shopper'),
            ('merchant', 'Merchant'),
            ('delivery_company', 'Delivery Company'),
            ('delivery', 'Delivery'),
        ],
        blank=True,
        null=True
    )

    # ربط المستخدم بشركة التوصيل (إذا كان نوعه delivery_company)
    delivery_company = models.ForeignKey(
        'orders.DeliveryCompany',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='company_users'
    )

    # ربط المستخدم بفرع التوصيل (إذا كان نوعه delivery)
    delivery_branch = models.ForeignKey(
        'orders.DeliveryBranch',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='branch_users'
    )

    # دعم مجموعات وصلاحيات مخصصة
    groups = models.ManyToManyField(
        Group,
        related_name='custom_user_groups',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups'
    )

    user_permissions = models.ManyToManyField(
        Permission,
        related_name='custom_user_permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions'
    )

    def __str__(self):
        return self.username


from django.db import models
from django.contrib.auth.hashers import check_password
from users.models import User

class UserPIN(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    pin_hash = models.CharField(max_length=128)

    def __str__(self):
        return f"PIN for {self.user.full_name or self.user.username}"

    def check_pin(self, raw_pin):
        return check_password(raw_pin, self.pin_hash)

class NotificationPreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    allow_notifications = models.BooleanField(default=True)
    email_notifications = models.BooleanField(default=False)  # ✅ جديد
    order_notifications = models.BooleanField(default=True)
    general_notifications = models.BooleanField(default=True)

    def __str__(self):
        return f"Notification settings for {self.user.username}"


class UserLanguagePreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    language_code = models.CharField(max_length=10, default='en')

# models.py
class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()

class Chat(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_chats')
    created_at = models.DateTimeField(auto_now_add=True)

class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
