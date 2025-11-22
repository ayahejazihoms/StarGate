from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.models import Avg, Count
from .models import ProductReview
from products.models import Product

@receiver(post_save, sender=ProductReview)
def update_product_rating(sender, instance, **kwargs):
    product = instance.product
    stats = product.reviews.aggregate(
        avg_rating=Avg('rating'),
        count_rating=Count('rating')
    )
    product.rating = stats['avg_rating'] or 0.0
    product.rating_count = stats['count_rating']
    product.save()
