

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from orders.models import Order, OrderItem
from products.models import Product
from django.db.models import Sum, Count
from datetime import datetime, timedelta


class SalesReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        store = request.user.store
        period = request.query_params.get('period', 'monthly')  # الافتراضي: شهري

        orders = Order.objects.filter(store=store, payment_status='paid')

        # تحديد المدة الزمنية
        today = datetime.today()
        if period == 'daily':
            start_date = today.replace(hour=0, minute=0, second=0)
        elif period == 'weekly':
            start_date = today - timedelta(days=7)
        else:  # monthly
            start_date = today - timedelta(days=30)

        filtered_orders = orders.filter(created_at__gte=start_date)

        # الحسابات
        total_sales = filtered_orders.aggregate(total=Sum('total_price'))['total'] or 0
        total_orders = filtered_orders.count()
        total_products = Product.objects.filter(store=store).count()

        # الأداء السابق
        previous_start = start_date - timedelta(days=30)
        previous_end = start_date
        previous_sales = orders.filter(created_at__range=(previous_start, previous_end)).aggregate(total=Sum('total_price'))['total'] or 0

        if previous_sales > 0:
            performance_change = round(((total_sales - previous_sales) / previous_sales) * 100, 2)
        else:
            performance_change = 100.0 if total_sales > 0 else 0.0

        # الاتجاهات الشهرية (ثابتة)
        monthly_trends = []
        for i in range(6, -1, -1):
            month = today.replace(day=1) - timedelta(days=30 * i)
            month_name = month.strftime('%B')
            month_orders = orders.filter(created_at__year=month.year, created_at__month=month.month)
            month_total = month_orders.aggregate(total=Sum('total_price'))['total'] or 0
            monthly_trends.append({'month': month_name, 'sales': month_total})

        return Response({
            'period': period,
            'total_sales': total_sales,
            'total_orders': total_orders,
            'total_products': total_products,
            'performance_change': performance_change,
            'monthly_trends': monthly_trends
        })
