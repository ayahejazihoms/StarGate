from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view
from .models import Category, Product, ProductVariant, Color, Size
from .serializers import ProductCreateSerializer

from rest_framework.parsers import MultiPartParser, FormParser

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view
from .models import Category, Product, ProductVariant, Color, Size
from .serializers import ProductCreateSerializer

class AddProductView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            store = request.user.store
        except:
            return Response({"error": "المستخدم لا يملك متجرًا"}, status=400)

        data = request.data.copy()

        # إنشاء أو ربط الفئة الفرعية
        new_subcategory_name = data.get('new_subcategory_name')
        parent_category_id = data.get('parent_category_id')

        if new_subcategory_name and parent_category_id:
            try:
                parent_category = Category.objects.get(id=parent_category_id)
                category, _ = Category.objects.get_or_create(name=new_subcategory_name, parent=parent_category)
                data['category'] = category.id
            except Category.DoesNotExist:
                return Response({"error": "الفئة الأب غير موجودة"}, status=400)

        serializer = ProductCreateSerializer(data=data, context={'store': store})
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "تم إضافة المنتج بنجاح"}, status=201)
        return Response(serializer.errors, status=400)


@api_view(['POST'])
def add_product_variants(request):
    user = request.user
    product_id = request.data.get('product_id')
    variants = request.data.get('variants', [])

    try:
        product = Product.objects.get(id=product_id, store__owner=user)
    except Product.DoesNotExist:
        return Response({'error': 'المنتج غير موجود أو لا تملكه'}, status=404)

    for v in variants:
        color_id = v.get('color_id')
        size_id = v.get('size_id')
        quantity = v.get('quantity', 0)

        if not all([color_id, size_id]):
            continue

        ProductVariant.objects.update_or_create(
            product=product,
            color_id=color_id,
            size_id=size_id,
            defaults={'quantity': quantity}
        )

    return Response({'message': 'تم حفظ التركيبات بنجاح'})


class ProductAttributesView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, product_id):
        try:
            product = Product.objects.get(id=product_id, store__owner=request.user)
        except Product.DoesNotExist:
            return Response({'error': 'المنتج غير موجود أو لا تملكه.'}, status=404)

        colors_ids = request.data.get('colors', [])
        new_colors_names = request.data.get('new_colors', [])
        sizes_ids = request.data.get('sizes', [])
        new_sizes_names = request.data.get('new_sizes', [])

        # ربط الألوان الموجودة
        if colors_ids:
            product.colors.set(Color.objects.filter(id__in=colors_ids))

        # إنشاء وربط الألوان الجديدة
        for color_name in new_colors_names:
            color_obj, _ = Color.objects.get_or_create(name=color_name)
            product.colors.add(color_obj)

        # ربط المقاسات الموجودة
        if sizes_ids:
            product.sizes.set(Size.objects.filter(id__in=sizes_ids))

        # إنشاء وربط المقاسات الجديدة
        for size_name in new_sizes_names:
            size_obj, _ = Size.objects.get_or_create(name=size_name)
            product.sizes.add(size_obj)
        return Response({'message': 'تم تحديث الخصائص بنجاح'})
    




class ProductImageUploadView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, product_id):
        try:
            product = Product.objects.get(id=product_id, store__owner=request.user)
        except Product.DoesNotExist:
            return Response({'error': 'المنتج غير موجود أو لا تملكه.'}, status=404)

        serializer = ProductImageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(product=product)
            return Response({'message': 'تم رفع الصورة بنجاح.'})
        return Response(serializer.errors, status=400)

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Product
from .serializers import ProductSerializer
from store.models import Store

class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Product.objects.filter(store__owner=self.request.user)

    def perform_create(self, serializer):
        store = Store.objects.get(owner=self.request.user)
        serializer.save(store=store)


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Product

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Product

class ToggleProductVisibilityView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            product = Product.objects.get(pk=pk, store__owner=request.user)
        except Product.DoesNotExist:
            return Response({'error': 'المنتج غير موجود'}, status=404)

        product.is_hidden = not product.is_hidden
        product.save()
        status = 'مخفي' if product.is_hidden else 'ظاهر'
        return Response({'message': f'تم تغيير حالة المنتج إلى {status}'})



from rest_framework import generics
from .models import Offer
from .serializers import OfferDisplaySerializer
from django.utils import timezone

class OfferDisplayAPIView(generics.ListAPIView):
    serializer_class = OfferDisplaySerializer

    def get_queryset(self):
        now = timezone.now()
        return Offer.objects.filter(is_active=True, start_date__lte=now, end_date__gte=now)


# products/views.py
from rest_framework import generics
from products.models import Category
from products.serializers import CategorySerializer

class MainCategoriesAPIView(generics.ListAPIView):
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.filter(parent__isnull=True)



# products/views.py
from rest_framework import generics
from products.models import Product, Category
from products.serializers import ProductListSerializer

class ProductsByMainCategoryView(generics.ListAPIView):
    serializer_class = ProductListSerializer

    def get_queryset(self):
        main_category_id = self.kwargs['category_id']
        # جلب الفئة الأم
        main_category = Category.objects.get(id=main_category_id)
        # جلب كل الفئات الفرعية التابعة لها
        subcategories = main_category.get_descendants(include_self=True)
        # عرض المنتجات المرتبطة بأي من هذه الفئات
        return Product.objects.filter(category__in=subcategories, is_hidden=False)



from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Product
from .serializers import ProductListSerializer

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Product, Category
from .serializers import ProductListSerializer

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Product, Category
from .serializers import ProductListSerializer

@api_view(['GET'])
def most_popular_products(request):
    category_id = request.GET.get('category_id')

    products = Product.objects.filter(is_hidden=False)

    if category_id:
        try:
            base_category = Category.objects.get(id=category_id)
            all_categories = base_category.get_descendants(include_self=True)
            products = products.filter(category__in=all_categories)
        except Category.DoesNotExist:
            products = Product.objects.none()

    products = products.order_by('-sold_count', '-rating')[:10]
    serializer = ProductListSerializer(products, many=True, context={'request': request})
    return Response(serializer.data)

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Product
from .serializers import ProductDetailSerializer
from rest_framework import status

@api_view(['GET'])
def product_detail(request, pk):
    try:
        product = Product.objects.get(pk=pk, is_hidden=False)
    except Product.DoesNotExist:
        return Response({'detail': 'المنتج غير موجود'}, status=status.HTTP_404_NOT_FOUND)

    serializer = ProductDetailSerializer(product, context={'request': request})
    return Response(serializer.data)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from products.models import Product

class CalculatePriceView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({'error': 'المنتج غير موجود'}, status=404)

        unit_price = product.original_price
        total_price = unit_price * quantity

        return Response({
            'unit_price': unit_price,
            'quantity': quantity,
            'total_price': total_price
        })
from rest_framework import viewsets, permissions
from .models import WishlistItem
from .serializers import WishlistItemSerializer

class WishlistViewSet(viewsets.ModelViewSet):
    serializer_class = WishlistItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return WishlistItem.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# products/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .serializers import WishlistCreateSerializer

class AddToWishlistView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = WishlistCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            item = serializer.save()
            return Response({'message': 'تمت إضافة المنتج إلى المفضلة بنجاح.'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RemoveFromWishlistView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, product_id):
        item = WishlistItem.objects.filter(user=request.user, product_id=product_id).first()
        if item:
            item.delete()
            return Response({'message': 'تم حذف المنتج من المفضلة بنجاح.'}, status=status.HTTP_204_NO_CONTENT)
        return Response({'error': 'المنتج غير موجود في المفضلة.'}, status=status.HTTP_404_NOT_FOUND)
    
    

# products/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .serializers import OfferCreateSerializer

class AddOfferView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = OfferCreateSerializer(data=request.data)
        if serializer.is_valid():
            offer = serializer.save()
            return Response({'message': 'تم إنشاء العرض بنجاح.', 'offer_id': offer.id}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




# offers/views.py

from django.utils import timezone
from datetime import timedelta
from .models import Offer
from store.models import Store
from notifications.utils import send_push_notification_v1
from django.http import JsonResponse

def create_offer(request):
    # 1. حدد المتجر (مثال: المتجر رقم 1)
    store = Store.objects.get(id=1)

    # 2. أنشئ العرض
    offer = Offer.objects.create(
        title="عرض جديد",
        description="خصم خاص",
        discount_type="percent",
        discount_value=30,
        start_date=timezone.now(),
        end_date=timezone.now() + timedelta(days=30),
        store=store
    )

    # 3. حدد المستخدم الذي تريد إرسال الإشعار له (مثلاً المستخدم الحالي)
    target_user = request.user

    # 4. أرسل الإشعار
    send_push_notification_v1(
        user=target_user,
        title="🎉 عرض جديد من المتجر!",
        body="خصم 30% على جميع المنتجات. سارع بالاستفادة!",
        data={"type": "offer", "offer_id": str(offer.id)}
    )

    return JsonResponse({"message": "تم إنشاء العرض وإرسال الإشعار."})
