from django.contrib import admin
from .models import CartItem, Order, OrderItem, ShippingAddress, OrderTracking ,DeliveryCompany ,DeliveryBranch

admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(ShippingAddress)
admin.site.register(OrderTracking)
admin.site.register(DeliveryCompany)
admin.site.register(DeliveryBranch)
