# search/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import SearchHistory
from .serializers import SearchHistorySerializer

class SearchHistoryListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        history = SearchHistory.objects.filter(user=request.user)
        serializer = SearchHistorySerializer(history, many=True)
        return Response(serializer.data)

class AddSearchTermView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        term = request.data.get('term')
        if term:
            SearchHistory.objects.create(user=request.user, term=term)
            return Response({'message': 'تم حفظ الكلمة في سجل البحث.'}, status=status.HTTP_201_CREATED)
        return Response({'error': 'يرجى إدخال كلمة بحث.'}, status=status.HTTP_400_BAD_REQUEST)

class DeleteSearchTermView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, term_id):
        term = SearchHistory.objects.filter(id=term_id, user=request.user).first()
        if term:
            term.delete()
            return Response({'message': 'تم حذف الكلمة من السجل.'}, status=status.HTTP_204_NO_CONTENT)
        return Response({'error': 'الكلمة غير موجودة.'}, status=status.HTTP_404_NOT_FOUND)

class ClearSearchHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        SearchHistory.objects.filter(user=request.user).delete()
        return Response({'message': 'تم مسح سجل البحث بالكامل.'}, status=status.HTTP_204_NO_CONTENT)


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from products.models import Product

from products.serializers import ProductSerializer

class ProductSearchView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        query = request.GET.get('q', '')
        if query:
            # حفظ الكلمة في سجل البحث
            SearchHistory.objects.create(user=request.user, term=query)

            # تنفيذ البحث
            products = Product.objects.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query)
            )
            serializer = ProductSerializer(products, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response({'error': 'يرجى إدخال كلمة بحث.'}, status=status.HTTP_400_BAD_REQUEST)



from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from products.models import Product
from products.serializers import ProductSerializer

class ProductFilterView(APIView):
    def get(self, request):
        category = request.GET.get('category')
        min_price = request.GET.get('min_price')
        max_price = request.GET.get('max_price')
        rating = request.GET.get('rating')
        ordering = request.GET.get('ordering')

        products = Product.objects.all()

        # تصفية حسب التصنيف
        if category and category.lower() != "all":
            products = products.filter(category__name__icontains=category)

        # تصفية حسب السعر
        if min_price:
            try:
                min_price = float(min_price)
                products = products.filter(original_price__gte=min_price)
            except ValueError:
                pass

        if max_price:
            try:
                max_price = float(max_price)
                products = products.filter(original_price__lte=max_price)
            except ValueError:
                pass

        # تصفية حسب التقييم
        if rating:
            try:
                rating = float(rating)
                products = products.filter(rating__gte=rating)
            except ValueError:
                pass

        # ترتيب النتائج
        if ordering:
            ordering = ordering.replace("price", "original_price")
            products = products.order_by(ordering)

        # تحويل النتائج إلى JSON
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    