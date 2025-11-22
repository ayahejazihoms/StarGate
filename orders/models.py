from django.db import models
from users.models import User
from store.models import Store
from products.models import Product
class DeliveryCompany(models.Model):
    name = models.CharField(max_length=100)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'account_type': 'delivery_company'},
        help_text="الحساب الوحيد المسموح له بإدارة الطلبات لهذه الشركة"
    )
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


YEMEN_GOVERNORATES = [
    "أمانة العاصمة", "عدن", "حضرموت", "تعز", "الحديدة", "إب", "صنعاء", "ذمار",
    "شبوة", "المهرة", "مأرب", "لحج", "البيضاء", "الجوف", "صعدة", "حجة",
    "المحويت", "ريمة", "عمران", "الضالع", "سقطرى", "الجزيرة (إن وجدت كمنطقة خاصة)"
]

class DeliveryBranch(models.Model):
    company = models.ForeignKey(DeliveryCompany, on_delete=models.CASCADE, related_name='branches')
    name = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    governorate = models.CharField(
        max_length=100,
        choices=[(g, g) for g in YEMEN_GOVERNORATES],
        null=True,
        blank=True
    )
    coverage_areas = models.JSONField(default=list, blank=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.name} - {self.city} ({self.governorate})"

class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    color = models.CharField(max_length=50, blank=True)
    size = models.CharField(max_length=10, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.user.username} - {self.product.name} ({self.color}, {self.size}) × {self.quantity}"

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    store = models.ForeignKey(Store, on_delete=models.SET_NULL, null=True, blank=True)
    area = models.CharField(max_length=100, null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('shipped', 'Shipped'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),  # ✅ أضفناها
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ], default='pending')
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50, choices=[
        ('credit_card', 'Credit Card'),
        ('apple_pay', 'Apple Pay'),
        ('paypal', 'PayPal'),
        ('alipay', 'Alipay'),
    ])
    payment_status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    ], default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    delivery_company = models.ForeignKey(DeliveryCompany, on_delete=models.SET_NULL, null=True, blank=True)
    delivery_branch = models.ForeignKey('DeliveryBranch', on_delete=models.SET_NULL, null=True, blank=True)  # ✅ جديد
    delivered_at = models.DateTimeField(null=True, blank=True)  # ✅ جديد
    completed_at = models.DateTimeField(null=True, blank=True)
    shipping_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # رسوم الشحن
    notes = models.TextField(blank=True, null=True)  # ملاحظات مثل "تغليف كهدية"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    color = models.CharField(max_length=50, blank=True)
    size = models.CharField(max_length=10, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

class ShippingAddress(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='shipping_address')
    full_name = models.CharField(max_length=100)
    street_address = models.CharField(max_length=255)
    apt_suite = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100)

class OrderTracking(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='tracking_events')
    status = models.CharField(max_length=50)
    location = models.CharField(max_length=255)
    timestamp = models.DateTimeField()
    def __str__(self):
            return f"Order #{self.id}"


class PaymentInfo(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE)
    last4 = models.CharField(max_length=4)
    brand = models.CharField(max_length=20)
    exp_month = models.IntegerField()
    exp_year = models.IntegerField()


    