# store/views.py
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .serializers import StoreCreateSerializer
from .models import Store

class CreateStoreView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # تحقق من أن المستخدم ليس لديه متجر مسبقًا
        if Store.objects.filter(owner=request.user).exists():
            return Response({"error": "لديك متجر بالفعل"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = StoreCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response({"message": "تم إنشاء المتجر بنجاح"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# store/views.py
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from orders.models import Order
from products.models import Product
from store.models import Store
from django.db.models import Sum

class MerchantDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            store = request.user.store
        except Store.DoesNotExist:
            return Response({"error": "لا يوجد متجر مرتبط بهذا المستخدم"}, status=404)

        total_sales = Order.objects.filter(store=store, payment_status='paid').aggregate(total=Sum('total_price'))['total'] or 0
        orders_count = Order.objects.filter(store=store).count()
        products_count = Product.objects.filter(store=store).count()

        return Response({
            "store_name": store.name,
            "total_sales": total_sales,
            "orders_count": orders_count,
            "products_count": products_count
        })


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from store.models import Store
from users.models import User

class MerchantProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        try:
            store = Store.objects.get(owner=user)
        except Store.DoesNotExist:
            return Response({'error': 'لا يوجد متجر مرتبط بهذا الحساب'}, status=404)

        return Response({
            'merchant_name': user.full_name,
            'store_id': store.id,
            'joined_year': user.date_joined.year,
            'store_name': store.name,
            'store_address': store.address,
            'contact_name': user.full_name,
            'contact_number': user.phone_number ,
            'email': user.email,
            'store_status': store.status,
            'store_address': store.address,
        })

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Store
from .serializers import StoreUpdateSerializer

class UpdateStoreProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        try:
            store = Store.objects.get(owner=request.user)
        except Store.DoesNotExist:
            return Response({'error': 'المتجر غير موجود'}, status=404)

        serializer = StoreUpdateSerializer(store, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'تم تحديث بيانات المتجر بنجاح', 'data': serializer.data})
        return Response(serializer.errors, status=400)
        

        