from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Order
from .serializers import OrderListSerializer
from django.shortcuts import render
from .serializers import OrderDetailSerializer
from products.models import Product, ProductVariant
from .models import CartItem 
from .models import  OrderItem, ShippingAddress
from store.models import Store 
from .utils import assign_branch_by_area  
from django.conf import settings
from .models import Order, PaymentInfo
from wallet.models import Wallet, WalletTransaction
import stripe
from orders.models import Order, ShippingAddress, PaymentInfo
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from orders.serializers import OrderListSerializer
from rest_framework import status
from users.models import User
from orders.models import DeliveryBranch, DeliveryCompany
from django.utils import timezone
from notifications.models import Notification

class OrderListView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        orders = Order.objects.filter(store__owner=request.user).order_by('-created_at')
        serializer = OrderListSerializer(orders, many=True)
        return Response(serializer.data)


class OrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id, store__owner=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'الطلب غير موجود أو لا تملكه.'}, status=404)

        serializer = OrderDetailSerializer(order)
        return Response(serializer.data)

class UpdateOrderStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        new_status = request.data.get('status')
        valid_statuses = ['pending', 'paid', 'shipped', 'in_transit', 'delivered', 'cancelled']

        if new_status not in valid_statuses:
            return Response({'error': 'الحالة غير صالحة'}, status=400)

        try:
            order = Order.objects.get(id=order_id, store__owner=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'الطلب غير موجود أو لا تملكه.'}, status=404)

        order.status = new_status
        order.save()

        return Response({'message': f'تم تحديث حالة الطلب إلى {new_status}'})

class MarkOrderAsShippedView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id, store__owner=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'الطلب غير موجود أو لا تملكه.'}, status=404)

        if order.status in ['cancelled', 'delivered']:
            return Response({'error': 'لا يمكن شحن طلب تم تسليمه أو إلغاؤه.'}, status=400)

        order.status = 'shipped'
        order.save()

        return Response({'message': 'تم تحديد الطلب كمشحون بنجاح.'})    
    
class AddMultipleToCartView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        items = request.data.get('items', [])
        added_items = []
        errors = []

        for item in items:
            product_id = item.get('product_id')
            color = item.get('color')
            size = item.get('size')
            quantity = int(item.get('quantity', 1))

            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                errors.append({'product_id': product_id, 'error': 'المنتج غير موجود'})
                continue

            variant = ProductVariant.objects.filter(
                product=product,
                color__name=color,
                size__name=size
            ).first()

            if not variant:
                errors.append({'product_id': product_id, 'error': 'التركيبة غير موجودة'})
                continue

            if quantity > variant.quantity:
                errors.append({'product_id': product_id, 'error': 'الكمية المطلوبة غير متوفرة'})
                continue

            CartItem.objects.create(
                user=request.user,
                product=product,
                color=color,
                size=size,
                quantity=quantity
            )

            added_items.append({
                'product_id': product_id,
                'color': color,
                'size': size,
                'quantity': quantity,
                'unit_price': product.original_price,
                'total_price': product.original_price * quantity
            })

        return Response({
            'added_items': added_items,
            'errors': errors
        }, status=201 if added_items else 400)

class CartDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart_items = CartItem.objects.filter(user=request.user)
        items_data = []
        total_price = 0

        for item in cart_items:
            unit_price = item.product.original_price
            item_total = unit_price * item.quantity
            total_price += item_total

            items_data.append({
                'product_id': item.product.id,
                'name': item.product.name,
                'image': item.product.image.url if item.product.image else None,
                'color': item.color,
                'size': item.size,
                'unit_price': unit_price,
                'quantity': item.quantity,
                'item_total': item_total
            })

        return Response({
            'items': items_data,
            'total_price': total_price,
            'currency': 'USD'
        })

class UpdateCartItemQuantityView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, item_id):
        try:
            cart_item = CartItem.objects.get(id=item_id, user=request.user)
        except CartItem.DoesNotExist:
            return Response({'error': 'العنصر غير موجود في السلة'}, status=404)

        new_quantity = int(request.data.get('quantity', cart_item.quantity))
        if new_quantity < 1:
            return Response({'error': 'الكمية يجب أن تكون 1 أو أكثر'}, status=400)

        cart_item.quantity = new_quantity
        cart_item.save()

        return Response({'message': 'تم تحديث الكمية بنجاح', 'new_quantity': new_quantity})

class DeleteCartItemView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):
        try:
            cart_item = CartItem.objects.get(id=item_id, user=request.user)
        except CartItem.DoesNotExist:
            return Response({'error': 'العنصر غير موجود'}, status=404)

        cart_item.delete()
        return Response({'message': 'تم حذف العنصر من السلة بنجاح'})

class CheckoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        cart_items = CartItem.objects.filter(user=request.user)
        if not cart_items.exists():
            return Response({'error': 'السلة فارغة'}, status=400)

        # بيانات الشحن
        shipping_data = request.data.get('shipping_address', {})
        required_fields = ['full_name', 'street_address', 'city', 'postal_code', 'country']
        for field in required_fields:
            if not shipping_data.get(field):
                return Response({'error': f'الحقل {field} مطلوب'}, status=400)

        # حساب السعر الإجمالي
        total_price = sum(item.product.original_price * item.quantity for item in cart_items)

        # إنشاء الطلب
        order = Order.objects.create(
            user=request.user,
            store=cart_items.first().product.store if hasattr(cart_items.first().product, 'store') else None,
            total_price=total_price,
            status='pending',
            payment_method='credit_card',
            payment_status='pending',
            area=shipping_data['city']  # ← نستخدم المدينة كمنطقة مؤقتًا
        )

        # حفظ العناصر
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                color=item.color,
                size=item.size,
                quantity=item.quantity,
                price=item.product.original_price
            )

        # حفظ عنوان الشحن
        ShippingAddress.objects.create(
            order=order,
            full_name=shipping_data['full_name'],
            street_address=shipping_data['street_address'],
            apt_suite=shipping_data.get('apt_suite', ''),
            city=shipping_data['city'],
            postal_code=shipping_data['postal_code'],
            country=shipping_data['country']
        )

        # إسناد الفرع تلقائيًا حسب المنطقة
        assign_branch_by_area(order)

        # حذف السلة
        cart_items.delete()

        return Response({'message': 'تم تنفيذ الطلب بنجاح', 'order_id': order.id}, status=201)

class SelectPaymentMethodView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        """
        عرض وسائل الدفع المتاحة للمستخدم لاختيار واحدة منها.
        """
        try:
            order = Order.objects.get(id=order_id, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'الطلب غير موجود'}, status=404)

        payment_methods = [
            {
                'key': 'credit_card',
                'label': 'Credit Card',
                'icons': ['visa', 'mastercard'],
                'description': 'ادفع باستخدام بطاقتك الائتمانية'
            },
            {
                'key': 'apple_pay',
                'label': 'Apple Pay',
                'icons': ['apple_pay'],
                'description': 'ادفع باستخدام Apple Pay'
            },
            {
                'key': 'paypal',
                'label': 'PayPal',
                'icons': ['paypal'],
                'description': 'ادفع باستخدام حساب PayPal'
            },
            {
                'key': 'alipay',
                'label': 'Alipay',
                'icons': ['alipay'],
                'description': 'ادفع باستخدام Alipay'
            },
            {
                'key': 'kuraimi',
                'label': 'كريمي',
                'icons': ['kuraimi'],
                'description': 'ادفع عبر محفظة كريمي'
            },
            {
                'key': 'jeeb',
                'label': 'جيب',
                'icons': ['jeeb'],
                'description': 'ادفع عبر محفظة جيب'
            },
            {
                'key': 'onecash',
                'label': 'ون كاش',
                'icons': ['onecash'],
                'description': 'ادفع عبر محفظة ون كاش'
            },
            {
                'key': 'cod',
                'label': 'الدفع عند الاستلام',
                'icons': ['cash'],
                'description': 'ادفع نقدًا عند استلام الطلب'
            }
        ]

        return Response({
            'order_id': order.id,
            'current_method': order.payment_method,
            'note': 'لن يتم الخصم حتى تراجع هذا الطلب في الشاشة التالية.',
            'payment_methods': payment_methods
        })

    def post(self, request, order_id):
        """
        حفظ وسيلة الدفع المختارة من قبل المستخدم.
        """
        method = request.data.get('method')
        valid_methods = [
            'credit_card', 'apple_pay', 'paypal', 'alipay',
            'kuraimi', 'jeeb', 'onecash', 'cod'
        ]

        if method not in valid_methods:
            return Response({'error': 'طريقة الدفع غير مدعومة'}, status=400)

        try:
            order = Order.objects.get(id=order_id, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'الطلب غير موجود'}, status=404)

        if order.payment_status == 'paid':
            return Response({'error': 'لا يمكن تغيير وسيلة الدفع بعد إتمام الدفع'}, status=400)

        order.payment_method = method
        order.payment_status = 'pending'
        order.save()

        next_step = 'تفاصيل البطاقة' if method == 'credit_card' else 'مراجعة الطلب'

        return Response({
            'message': 'تم اختيار طريقة الدفع بنجاح',
            'payment_method': method,
            'next_step': next_step
        })

stripe.api_key = settings.STRIPE_SECRET_KEY

class ProcessPaymentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'الطلب غير موجود'}, status=404)

        if order.payment_status == 'paid':
            return Response({'error': 'تم دفع هذا الطلب مسبقًا'}, status=400)

        method = order.payment_method
        amount_cents = int(order.total_price * 100)

        if method == 'credit_card':
            token = request.data.get('token')
            if not token:
                return Response({'error': 'رمز البطاقة مفقود'}, status=400)
            try:
                charge = stripe.Charge.create(
                    amount=amount_cents,
                    currency='usd',
                    description=f"Order #{order.id}",
                    source=token
                )

                # استخراج بيانات البطاقة وتخزينها
                card = charge.payment_method_details.card
                PaymentInfo.objects.create(
                    order=order,
                    last4=card.last4,
                    brand=card.brand,
                    exp_month=card.exp_month,
                    exp_year=card.exp_year
                )

                order.payment_status = 'paid'
                order.status = 'paid'
                order.save()

                return Response({
                    'message': 'تم الدفع بنجاح عبر البطاقة',
                    'charge_id': charge.id
                })

            except stripe.error.CardError:
                order.payment_status = 'failed'
                order.save()
                return Response({'error': 'فشل الدفع عبر البطاقة'}, status=402)

        elif method == 'wallet':
            try:
                wallet = Wallet.objects.get(user=request.user)
            except Wallet.DoesNotExist:
                return Response({'error': 'لا يوجد محفظة لهذا المستخدم'}, status=404)

            if wallet.balance < order.total_price:
                return Response({'error': 'الرصيد غير كافٍ في المحفظة'}, status=400)

            wallet.balance -= order.total_price
            wallet.save()

            WalletTransaction.objects.create(
                wallet=wallet,
                amount=order.total_price,
                transaction_type='debit',
                description=f"دفع طلب #{order.id}"
            )

            order.payment_status = 'paid'
            order.status = 'paid'
            order.save()

            return Response({'message': 'تم الدفع بنجاح من المحفظة'})

        elif method in ['paypal', 'apple_pay', 'alipay']:
            return Response({
                'message': f'يجب تنفيذ الدفع عبر {method} من الواجهة الخارجية',
                'next_step': 'redirect_to_gateway'
            })

        else:
            return Response({'error': 'وسيلة الدفع غير مدعومة'}, status=400)

class CheckoutReviewView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'الطلب غير موجود'}, status=404)

        # جلب عنوان الشحن المرتبط بالطلب
        try:
            shipping = ShippingAddress.objects.get(order=order)
            shipping_data = {
                'name': shipping.full_name,
                'street': shipping.street_address,
                'apt_suite': shipping.apt_suite,
                'city': shipping.city,
                'postal_code': shipping.postal_code,
                'country': shipping.country
            }
        except ShippingAddress.DoesNotExist:
            shipping_data = {}

        # جلب بيانات البطاقة الحقيقية من PaymentInfo
        card_info = {}
        if order.payment_method == 'credit_card':
            try:
                payment_info = PaymentInfo.objects.get(order=order)
                card_info = {
                    'last4': payment_info.last4,
                    'exp': f"{payment_info.exp_month}/{payment_info.exp_year}",
                    'brand': payment_info.brand
                }
            except PaymentInfo.DoesNotExist:
                card_info = {}

        data = {
            'step': 3,
            'step_label': 'Review',
            'message': 'يرجى تأكيد الطلب قبل الإرسال. بالضغط على زر "Submit Order"، فإنك توافق على الشروط وسياسة الخصوصية.',
            'order_id': order.id,
            'total_price': order.total_price,
            'payment_method': order.payment_method,
            'payment_status': order.payment_status,
            'card_info': card_info,
            'shipping_address': shipping_data,
            'submit_button_label': 'Submit Order'
        }

        return Response(data)

class OrderListByStatusView(APIView):
    """
    API لعرض الطلبات حسب الحالة (جارية أو مكتملة)
    الفلتر يتم عبر باراميتر status = ongoing أو completed
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.account_type != 'shopper':
            return Response({'error': 'صلاحية غير مسموحة'}, status=403)

        status_filter = request.query_params.get('status')

        if status_filter == 'ongoing':
            statuses = ['pending', 'paid', 'shipped', 'in_transit']
        elif status_filter == 'completed':
            statuses = ['delivered', 'cancelled', 'completed']
        else:
            return Response({'error': 'فلتر الحالة غير صالح'}, status=400)

        orders = Order.objects.filter(
            user=request.user,
            status__in=statuses
        ).order_by('-created_at')

        serializer = OrderListSerializer(orders, many=True)
        return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_branch_user(request):
    if request.user.account_type != 'delivery_company':
        return Response({'error': 'صلاحية غير مسموحة'}, status=403)

    email = request.data.get('email')
    password = request.data.get('password')
    branch_id = request.data.get('branch_id')

    if not all([email, password, branch_id]):
        return Response({'error': 'جميع الحقول مطلوبة'}, status=400)

    try:
        branch = DeliveryBranch.objects.get(id=branch_id, company=request.user.delivery_company)
    except DeliveryBranch.DoesNotExist:
        return Response({'error': 'الفرع غير موجود أو لا يتبع هذه الشركة'}, status=404)

    if User.objects.filter(email=email).exists():
        return Response({'error': 'البريد الإلكتروني مستخدم بالفعل'}, status=400)

    user = User.objects.create_user(
        username=email,
        email=email,
        password=password,
        account_type='delivery',
        delivery_branch=branch
    )

    return Response({
        'message': 'تم إنشاء حساب المكتب بنجاح',
        'email': email,
        'password': password,
        'branch': branch.name
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_branch_with_user(request):
    if request.user.account_type != 'delivery_company':
        return Response({'error': 'صلاحية غير مسموحة'}, status=403)

    data = request.data
    required_fields = ['branch_name', 'city', 'governorate', 'address', 'phone', 'email', 'password', 'coverage_areas']
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return Response({'error': f'الحقول التالية مطلوبة: {", ".join(missing_fields)}'}, status=400)

    if User.objects.filter(email=data['email']).exists():
        return Response({'error': 'البريد الإلكتروني مستخدم بالفعل'}, status=400)

    # معالجة المناطق المغطاة
    coverage = data['coverage_areas']
    if isinstance(coverage, str):
        coverage = [area.strip() for area in coverage.split(',')]

    # إنشاء الفرع
    branch = DeliveryBranch.objects.create(
        company=request.user.delivery_company,
        name=data['branch_name'],
        city=data['city'],
        governorate=data['governorate'],
        address=data['address'],
        phone=data['phone'],
        coverage_areas=coverage
    )

    # إنشاء المستخدم المرتبط بالفرع
    user = User.objects.create_user(
        username=data['email'],
        email=data['email'],
        password=data['password'],
        account_type='delivery',
        delivery_branch=branch
    )
    return Response({
        'message': 'تم إنشاء الفرع والمستخدم بنجاح',
        'branch': {
            'id': branch.id,
            'name': branch.name,
            'city': branch.city,
            'governorate': branch.governorate,
            'coverage_areas': branch.coverage_areas
        },
        'user': {
            'id': user.id,
            'email': user.email
        }
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def company_dashboard(request):
    if request.user.account_type != 'delivery_company':
        return Response({'error': 'صلاحية غير مسموحة'}, status=403)
    company = request.user.delivery_company
    branches = company.branches.all()
    orders = Order.objects.filter(delivery_branch__in=branches)
    total_orders = orders.count()
    delivered_orders = orders.filter(status='delivered').count()
    pending_orders = orders.filter(status='pending').count()
    cancelled_orders = orders.filter(status='cancelled').count()

    branch_data = []
    for branch in branches:
        branch_orders = orders.filter(delivery_branch=branch)
        branch_data.append({
            'id': branch.id,
            'name': branch.name,
            'city': branch.city,
            'phone': branch.phone,
            'orders_count': branch_orders.count()
        })
    return Response({
        'company': {
            'id': company.id,
            'name': company.name,
            'email': company.email,
            'phone': company.phone,
            'address': company.address,
            'active': company.active
        },
        'stats': {
            'total_orders': total_orders,
            'delivered': delivered_orders,
            'pending': pending_orders,
            'cancelled': cancelled_orders
        },
        'branches': branch_data
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def branch_dashboard(request):
    if request.user.account_type != 'delivery':
        return Response({'error': 'صلاحية غير مسموحة'}, status=403)
    branch = request.user.delivery_branch
    if not branch:
        return Response({'error': 'لا يوجد فرع مرتبط بهذا الحساب'}, status=404)
    orders = Order.objects.filter(delivery_branch=branch).order_by('-created_at')
    total_orders = orders.count()
    delivered = orders.filter(status='delivered').count()
    pending = orders.filter(status='pending').count()
    cancelled = orders.filter(status='cancelled').count()

    recent_orders = [{
        'id': order.id,
        'customer': order.user.full_name,
        'status': order.status,
        'created_at': order.created_at
    } for order in orders[:10]]

    return Response({
        'branch': {
            'id': branch.id,
            'name': branch.name,
            'city': branch.city,
            'phone': branch.phone
        },
        'stats': {
            'total_orders': total_orders,
            'delivered': delivered,
            'pending': pending,
            'cancelled': cancelled
        },
        'recent_orders': recent_orders
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_order_status(request, order_id):
    if request.user.account_type != 'delivery':
        return Response({'error': 'صلاحية غير مسموحة'}, status=403)

    try:
        order = Order.objects.get(id=order_id, delivery_branch=request.user.delivery_branch)
    except Order.DoesNotExist:
        return Response({'error': 'الطلب غير موجود أو لا يتبع هذا الفرع'}, status=404)

    new_status = request.data.get('status')
    allowed_statuses = ['in_transit', 'delivered', 'completed', 'cancelled']

    if new_status not in allowed_statuses:
        return Response({'error': 'الحالة غير مسموحة'}, status=400)

    order.status = new_status
    if new_status == 'delivered':
        order.delivered_at = timezone.now()
    elif new_status == 'completed':
        order.completed_at = timezone.now()  # تأكد من وجود هذا الحقل في النموذج
    order.save()
    return Response({'message': f'تم تحديث حالة الطلب إلى {new_status}'})

class TrackOrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id, user=request.user)
        except Order.DoesNotExist:
            return Response({'error': 'الطلب غير موجود أو لا يخصك.'}, status=404)

        item = order.items.first()
        product = item.product if item and item.product else None

        # بيانات التتبع
        tracking_events = order.tracking_events.order_by('-timestamp')
        tracking_data = [
            {
                "status": t.status,
                "date": t.timestamp.strftime('%b %d'),
                "time": t.timestamp.strftime('%I:%M %p'),
                "location": t.location
            }
            for t in tracking_events
        ]

        # معالجة الصورة
        image_url = ""
        if product and product.image:
            image_url = request.build_absolute_uri(product.image.url)

        # الاستجابة النهائية
        response = {
            "product": {
                "name": product.name if product else "",
                "price": str(item.price) if item else "",
                "color": item.color if item and item.color else "",
                "size": item.size if item and item.size else "",
                "image": image_url
            },
            "current_status": tracking_events.first().status if tracking_events else order.status,
            "tracking": tracking_data
        }
        return Response(response)

class CancelOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        user = request.user
        try:
            order = Order.objects.get(id=order_id, user=user)
        except Order.DoesNotExist:
            return Response({"detail": "الطلب غير موجود."}, status=status.HTTP_404_NOT_FOUND)

        if order.status in ['cancelled', 'shipped', 'in_transit', 'delivered', 'completed']:
            return Response({"detail": "لا يمكن إلغاء هذا الطلب في حالته الحالية."}, status=status.HTTP_400_BAD_REQUEST)

        order.status = 'cancelled'
        order.save()

        Notification.objects.create(
            user=user,
            title="Order Cancelled",
            message="You have successfully cancelled your recent order.",
            type="order"
        )
        return Response({"detail": "تم إلغاء الطلب بنجاح."}, status=status.HTTP_200_OK)
