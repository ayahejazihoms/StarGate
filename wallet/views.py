from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from wallet.models import Wallet, WalletCard, WalletTopUp, WalletTransaction

class WalletOverviewView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            wallet = Wallet.objects.get(user=request.user)
        except Wallet.DoesNotExist:
            return Response({'error': 'لا توجد محفظة لهذا المستخدم.'}, status=404)

        # البطاقة الأخيرة
        card = WalletCard.objects.filter(user=request.user).order_by('-added_at').first()
        card_data = {
            "cardholder_name": card.cardholder_name,
            "last4": card.card_number_last4,
            "expiration": card.expiration_date,
            "type": card.card_type,
        } if card else {}

        # آخر عمليات الشحن
        topups = WalletTopUp.objects.filter(wallet=wallet).order_by('-created_at')[:3]
        topup_data = [
            {
                "amount": str(t.amount),
                "method": t.method,
                "status": t.status,
                "date": t.created_at.strftime('%b %d, %Y'),
                "time": t.created_at.strftime('%I:%M %p'),
            }
            for t in topups
        ]

        # آخر المعاملات
        transactions = WalletTransaction.objects.filter(wallet=wallet).order_by('-created_at')[:5]
        transaction_data = [
            {
                "description": t.description,
                "amount": str(t.amount),
                "type": t.transaction_type,
                "date": t.created_at.strftime('%b %d, %Y'),
                "time": t.created_at.strftime('%I:%M %p'),
            }
            for t in transactions
        ]

        return Response({
            "balance": str(wallet.balance),
            "card": card_data,
            "topups": topup_data,
            "transactions": transaction_data
        })


class WalletTopUpAmountView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        amount = request.data.get('amount')

        if not amount or float(amount) <= 0:
            return Response({'error': 'يرجى إدخال مبلغ صالح.'}, status=400)

        request.session['topup_amount'] = amount  # حفظ مؤقت للمبلغ

        return Response({'message': 'تم حفظ المبلغ، انتقل لاختيار طريقة الدفع.'})


class WalletTopUpMethodView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        method = request.data.get('method')
        amount = request.session.get('topup_amount')

        if not amount:
            return Response({'error': 'لم يتم تحديد المبلغ بعد.'}, status=400)

        if method not in ['credit_card', 'apple_pay', 'paypal', 'google_pay', 'alipay']:
            return Response({'error': 'طريقة الدفع غير مدعومة.'}, status=400)

        wallet = Wallet.objects.get(user=request.user)

        topup = WalletTopUp.objects.create(
            wallet=wallet,
            amount=amount,
            method=method,
            status='pending'
        )

        return Response({
            'message': 'تم تسجيل عملية الشحن، بانتظار المعالجة.',
            'topup_id': topup.id
        }, status=201)
        
class WalletTopUpMethodView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        method = request.data.get('method')
        amount = request.session.get('topup_amount')

        if not amount:
            return Response({'error': 'لم يتم تحديد المبلغ بعد.'}, status=400)

        if method not in ['credit_card', 'apple_pay', 'paypal', 'google_pay', 'alipay']:
            return Response({'error': 'طريقة الدفع غير مدعومة.'}, status=400)

        wallet = Wallet.objects.get(user=request.user)

        topup = WalletTopUp.objects.create(
            wallet=wallet,
            amount=amount,
            method=method,
            status='pending'
        )

        return Response({
            'message': 'تم تسجيل عملية الشحن، بانتظار المعالجة.',
            'topup_id': topup.id
        }, status=201)


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Wallet, WalletTopUp, WalletTransaction
from users.models import UserPIN

class ConfirmTopUpWithPINView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, topup_id):
        pin_input = request.data.get('pin')

        if not pin_input or len(pin_input) != 4:
            return Response({'error': 'يرجى إدخال رمز PIN مكون من 4 أرقام.'}, status=400)

        try:
            topup = WalletTopUp.objects.get(id=topup_id, wallet__user=request.user, status='pending')
        except WalletTopUp.DoesNotExist:
            return Response({'error': 'عملية الشحن غير موجودة أو تم تنفيذها مسبقًا.'}, status=404)

        try:
            user_pin = UserPIN.objects.get(user=request.user)
        except UserPIN.DoesNotExist:
            return Response({'error': 'لم يتم إعداد رمز PIN لهذا المستخدم.'}, status=403)

        if not user_pin.check_pin(pin_input):
            return Response({'error': 'رمز PIN غير صحيح.'}, status=401)

        # تنفيذ الشحن
        wallet = topup.wallet
        wallet.balance += topup.amount
        wallet.save()

        topup.status = 'completed'
        topup.save()

        WalletTransaction.objects.create(
            wallet=wallet,
            amount=topup.amount,
            transaction_type='credit',
            description=f"شحن المحفظة عبر {topup.method}"
        )

        return Response({'message': 'تم شحن المحفظة بنجاح.'}, status=200)
