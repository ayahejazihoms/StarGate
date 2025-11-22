from rest_framework import generics
from .serializers import RegisterSerializer
from .models import User
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from .serializers import LoginSerializer , AccountTypeSerializer
from .models import User
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.core.mail import send_mail
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import User
import random
from django.core.cache import cache
from django.core.mail import send_mail




class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        user = authenticate(request, username=email, password=password)

        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                "message": "تم تسجيل الدخول بنجاح",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": {
                    "full_name": user.full_name,
                    "email": user.email,
                    "phone_number": user.phone_number
                }
            }, status=status.HTTP_200_OK)
        else:
            return Response({"error": "بيانات الدخول غير صحيحة"}, status=status.HTTP_401_UNAUTHORIZED)


from django.conf import settings

class ForgotPasswordView(APIView):
    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({"error": "يرجى إدخال البريد الإلكتروني"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"error": "لا يوجد حساب مرتبط بهذا البريد"}, status=status.HTTP_404_NOT_FOUND)

        otp = str(random.randint(1000, 9999))
        cache.set(f"otp_{email}", otp, timeout=300)  # حفظ الرمز لمدة 5 دقائق

        send_mail(
            subject="رمز التحقق لإعادة تعيين كلمة المرور",
            message=f"رمز التحقق الخاص بك هو: {otp}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
        )

        return Response({"message": "تم إرسال رمز التحقق إلى بريدك الإلكتروني"}, status=status.HTTP_200_OK)
class VerifyOTPView(APIView):
    def post(self, request):
        email = request.data.get('email', '').strip().lower()
        otp_input = str(request.data.get('otp', '')).strip()

        if not email or not otp_input:
            return Response({"error": "يرجى إدخال البريد الإلكتروني والرمز"}, status=status.HTTP_400_BAD_REQUEST)

        otp_stored = cache.get(f"otp_{email}")
        if not otp_stored:
            return Response({"error": "الرمز غير موجود أو منتهي"}, status=status.HTTP_400_BAD_REQUEST)

        if otp_stored == otp_input:
            cache.set(f"otp_verified_{email}", True, timeout=600)
            cache.set("otp_email_for_reset", email, timeout=600)  # ✅ هذا هو التعديل المطلوب
            return Response({"message": "تم التحقق من الرمز بنجاح"}, status=status.HTTP_200_OK)
        else:
            return Response({"error": "رمز غير صحيح"}, status=status.HTTP_400_BAD_REQUEST)


import re
class ResetPasswordView(APIView):
    def post(self, request):
        password = request.data.get('new_password', '').strip()
        confirm = request.data.get('confirm_password', '').strip()
        email = cache.get("otp_email_for_reset")

        if not email:
            return Response({"error": "انتهت صلاحية الجلسة أو لم يتم التحقق من البريد"}, status=status.HTTP_403_FORBIDDEN)

        if not password or not confirm:
            return Response({"error": "يرجى إدخال كلمة المرور وتأكيدها"}, status=status.HTTP_400_BAD_REQUEST)

        if password != confirm:
            return Response({"error": "كلمتا المرور غير متطابقتين"}, status=status.HTTP_400_BAD_REQUEST)

        if len(password) < 8 or \
           not re.search(r'[A-Z]', password) or \
           not re.search(r'[a-z]', password) or \
           not re.search(r'\d', password) or \
           not re.search(r'[^\w\s]', password):
            return Response({
                "error": "كلمة المرور ضعيفة. يجب أن تحتوي على 8 أحرف على الأقل، حرف كبير، حرف صغير، رقم، ورمز خاص."
            }, status=status.HTTP_400_BAD_REQUEST)

        verified = cache.get(f"otp_verified_{email}")
        if not verified:
            return Response({"error": "لم يتم التحقق من البريد أو انتهت صلاحية الرمز"}, status=status.HTTP_403_FORBIDDEN)

        try:
            user = User.objects.get(email=email)
            user.set_password(password)
            user.save()
            cache.delete(f"otp_verified_{email}")
            cache.delete("otp_email_for_reset")

            return Response({"message": "تم تغيير كلمة المرور بنجاح"}, status=status.HTTP_200_OK)

        except User.DoesNotExist:
            return Response({"error": "لا يوجد حساب مرتبط بهذا البريد"}, status=status.HTTP_404_NOT_FOUND)

from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from orders.models import DeliveryCompany  # تأكد من الاستيراد
from users.serializers import AccountTypeSerializer  # حسب مكانه

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .serializers import AccountTypeSerializer
from orders.models import DeliveryCompany

class ChooseAccountTypeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.account_type:
            return Response({"error": "نوع الحساب تم تحديده مسبقًا"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = AccountTypeSerializer(instance=request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()

            # ✅ بعد الحفظ، تحقق من نوع الحساب الحالي
            if request.user.account_type == 'delivery_company':
                delivery_company = DeliveryCompany.objects.create(
                    user=request.user,  # ✅ تمرير المستخدم إلزامي
                    name=request.user.full_name or request.user.username,
                    phone=request.user.phone_number,
                    email=request.user.email
                )
                request.user.delivery_company = delivery_company
                request.user.save()

            return Response({"message": "تم اختيار نوع الحساب بنجاح"}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .serializers import ShopperProfileUpdateSerializer

class UpdateShopperProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        if request.user.account_type != 'shopper':
            return Response({'error': 'هذا المستخدم ليس متسوقًا'}, status=403)

        serializer = ShopperProfileUpdateSerializer(instance=request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'تم تحديث الملف الشخصي بنجاح', 'data': serializer.data})
        return Response(serializer.errors, status=400)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import UserPIN
from .serializers import UserPINSerializer

class SetOrUpdatePINView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            pin_instance = UserPIN.objects.get(user=request.user)
            serializer = UserPINSerializer(instance=pin_instance, data=request.data, context={'request': request})
        except UserPIN.DoesNotExist:
            serializer = UserPINSerializer(data=request.data, context={'request': request})

        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'تم حفظ رمز PIN بنجاح'})
        return Response(serializer.errors, status=400)


class EnableFingerprintView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request.user.fingerprint_enabled = True
        request.user.save()
        return Response({'message': 'تم تفعيل البصمة بنجاح'})    

# users/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from users.serializers import UserProfileSerializer

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user, context={'request': request})
        return Response(serializer.data)

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)



class EditProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'تم تحديث الملف الشخصي بنجاح'})
        return Response(serializer.errors, status=400)

from django.contrib.auth.hashers import check_password

class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        old = request.data.get('old_password')
        new = request.data.get('new_password')

        if not check_password(old, request.user.password):
            return Response({'error': 'كلمة المرور الحالية غير صحيحة'}, status=400)

        request.user.set_password(new)
        request.user.save()
        return Response({'message': 'تم تغيير كلمة المرور بنجاح'})
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

class ChangeLanguageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        lang = request.data.get('language')
        supported_languages = ['en', 'ar', 'id', 'fr', 'de', 'es', 'tr', 'zh', 'ru']

        if lang not in supported_languages:
            return Response({'error': 'اللغة غير مدعومة'}, status=400)

        request.user.language = lang
        request.user.save()
        return Response({'message': 'تم تغيير اللغة بنجاح', 'language': lang})


from .models import NotificationPreference
from .serializers import NotificationPreferenceSerializer

# users/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import NotificationPreference
from .serializers import NotificationPreferenceSerializer

class NotificationSettingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        prefs, _ = NotificationPreference.objects.get_or_create(user=request.user)
        serializer = NotificationPreferenceSerializer(prefs)
        return Response(serializer.data)

    def put(self, request):
        prefs, _ = NotificationPreference.objects.get_or_create(user=request.user)
        serializer = NotificationPreferenceSerializer(prefs, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'تم تحديث إعدادات الإشعارات', 'data': serializer.data})
        return Response(serializer.errors, status=400)

from rest_framework_simplejwt.tokens import RefreshToken

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            token = RefreshToken(request.data.get("refresh"))
            token.blacklist()
            return Response({'message': 'تم تسجيل الخروج بنجاح'})
        except Exception:
            return Response({'error': 'فشل تسجيل الخروج'}, status=400)
    

# views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import FAQ , Message , Chat
from .serializers import FAQSerializer

class FAQListView(APIView):
    def get(self, request):
        faqs = FAQ.objects.all()
        serializer = FAQSerializer(faqs, many=True)
        return Response(serializer.data)
class FAQSearchView(APIView):
    def get(self, request):
        query = request.GET.get('q', '')
        faqs = FAQ.objects.filter(question__icontains=query)
        serializer = FAQSerializer(faqs, many=True)
        return Response(serializer.data)
from django.core.mail import send_mail
from django.conf import settings

class EmailSupportView(APIView):
    def post(self, request):
        subject = request.data.get('subject')
        message = request.data.get('message')
        user_email = request.user.email

        send_mail(
            subject=f"Support Request from {user_email}",
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.SUPPORT_EMAIL],
        )

        return Response({'message': 'تم إرسال الرسالة إلى الدعم بنجاح'})

class StartChatView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        recipient_id = request.data.get('recipient_id')
        recipient = User.objects.filter(id=recipient_id, is_staff=True).first()
        if not recipient:
            return Response({'error': 'الموظف غير موجود'}, status=404)

        chat, _ = Chat.objects.get_or_create(user=request.user, recipient=recipient)
        return Response({'chat_id': chat.id})
from .serializers import MessageSerializer

class SendMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        chat_id = request.data.get('chat_id')
        message = request.data.get('message')
        chat = Chat.objects.filter(id=chat_id).first()
        if not chat:
            return Response({'error': 'المحادثة غير موجودة'}, status=404)

        msg = Message.objects.create(chat=chat, sender=request.user, content=message)
        return Response({'message': 'تم إرسال الرسالة', 'data': MessageSerializer(msg).data})
    
class ChatMessagesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, chat_id):
        chat = Chat.objects.filter(id=chat_id).first()
        if not chat:
            return Response({'error': 'المحادثة غير موجودة'}, status=404)

        messages = chat.messages.order_by('timestamp')
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)
    