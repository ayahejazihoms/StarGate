from rest_framework import serializers
from .models import Order, OrderItem, ShippingAddress

# ✅ تفاصيل المنتج داخل الطلب
class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['product', 'color', 'size', 'quantity', 'price']

# ✅ قائمة الطلبات مع أول منتج واسم العميل
class OrderListSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source='user.full_name', read_only=True)
    product_name = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'customer_name', 'product_name', 'status', 'items']

    def get_product_name(self, obj):
        first_item = obj.items.first()
        return first_item.product.name if first_item and first_item.product else ''

# ✅ تفاصيل المنتج باسم المنتج فقط
class OrderItemDetailSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['product_name', 'color', 'size', 'quantity', 'price']

# ✅ عنوان الشحن بدون ربط الطلب
class ShippingAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        exclude = ['order']

from .models import Order, OrderItem, ShippingAddress, OrderTracking, PaymentInfo

class OrderItemDetailSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['product_name', 'color', 'size', 'quantity', 'price']


class ShippingAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        exclude = ['order']


class OrderTrackingSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderTracking
        fields = ['status', 'location', 'timestamp']


class PaymentInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentInfo
        fields = ['last4', 'brand', 'exp_month', 'exp_year']


class OrderDetailSerializer(serializers.ModelSerializer):
    items = OrderItemDetailSerializer(many=True, read_only=True)
    shipping_address = ShippingAddressSerializer(read_only=True)
    tracking_events = OrderTrackingSerializer(many=True, read_only=True)
    payment_info = PaymentInfoSerializer(read_only=True)
    customer_name = serializers.CharField(source='user.full_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    notes = serializers.CharField(read_only=True)
    order_number = serializers.SerializerMethodField()
    order_date = serializers.DateTimeField(source='created_at', format="%Y-%m-%d", read_only=True)
    subtotal = serializers.SerializerMethodField()
    shipping_fee = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    total = serializers.DecimalField(source='total_price', max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Order
        fields = [
            'order_number', 'order_date',
            'customer_name', 'email', 'phone',
            'status', 'payment_method', 'payment_status',
            'subtotal', 'shipping_fee', 'total',
            'shipping_address', 'items',
            'tracking_events', 'payment_info', 'notes'
        ]

    def get_order_number(self, obj):
        return f"Order #{obj.id}"

    def get_subtotal(self, obj):
        return sum(item.price * item.quantity for item in obj.items.all())
