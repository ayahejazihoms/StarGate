from django.db import models
from mptt.models import MPTTModel, TreeForeignKey
from store.models import Store
from django.utils import timezone
from datetime import timedelta
from users.models import User
class Color(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class Size(models.Model):
    name = models.CharField(max_length=10)

    def __str__(self):
        return self.name


class Category(MPTTModel):
    name = models.CharField(max_length=100, unique=True)
    icon = models.ImageField(upload_to='category_icons/', blank=True, null=True)

    parent = TreeForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories'
    )

    class MPTTMeta:
        order_insertion_by = ['name']

    def __str__(self):
        return f"{self.parent.name} > {self.name}" if self.parent else self.name

class Product(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    name = models.CharField(max_length=100)
    original_price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    colors = models.ManyToManyField(Color, blank=True)
    sizes = models.ManyToManyField(Size, blank=True)
    is_hidden = models.BooleanField(default=False)
  
    sold_count = models.PositiveIntegerField(default=0)
    rating = models.FloatField(default=0.0)
    rating_count = models.PositiveIntegerField(default=0)



    def __str__(self):
        return self.name


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='product_images/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"صورة لـ {self.product.name}"


class Offer(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    
    discount_type = models.CharField(
    max_length=10,
    choices=[('percent', 'نسبة'), ('fixed', 'مبلغ')],
    default='percent'  # ← هذا هو المطلوب
)

    discount_value = models.DecimalField(
    max_digits=10,
    decimal_places=2,
    default=0.0  # ← هذه القيمة ستُستخدم للسجلات القديمة
)

    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(default=timezone.now() + timedelta(days=30))
    
    is_active = models.BooleanField(default=True)
    products = models.ManyToManyField(Product, related_name='offers', blank=True)
    def __str__(self):
        return self.title
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='offers', default=1)
    image = models.ImageField(upload_to='offers/', blank=True, null=True)




class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    color = models.ForeignKey(Color, on_delete=models.CASCADE)
    size = models.ForeignKey(Size, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.product.name} - {self.color.name} - {self.size.name}"
    

class WishlistItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist_items')
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='wishlisted_by')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"    