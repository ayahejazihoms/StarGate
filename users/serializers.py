from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True, required=True)
    agree_terms = serializers.BooleanField(write_only=True)

    class Meta:
        model = User
        fields = [
            'full_name',
            'email',
            'phone_number',
            'password',
            'confirm_password',
            'agree_terms',
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"password": "كلمات المرور غير متطابقة."})
        if not attrs.get('agree_terms'):
            raise serializers.ValidationError({"agree_terms": "يجب الموافقة على الشروط وسياسة الخصوصية."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        validated_data.pop('agree_terms')

        user = User.objects.create_user(
            username=validated_data['email'],
            email=validated_data['email'],
            full_name=validated_data['full_name'],
            phone_number=validated_data['phone_number'],
            password=validated_data['password']
        )

        # توليد التوكن
        refresh = RefreshToken.for_user(user)
        self.token_data = {
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }

        return user

    def to_representation(self, instance):
        data = {
            "full_name": instance.full_name,
            "email": instance.email,
            "phone_number": instance.phone_number,
        }
        data.update(self.token_data)
        return data



class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

# users/serializers.py
from rest_framework import serializers
from .models import User

class AccountTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['account_type']

from rest_framework import serializers
from .models import User

class ShopperProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['full_name', 'date_of_birth', 'gender', 'profile_image']


from rest_framework import serializers
from .models import UserPIN
from django.contrib.auth.hashers import make_password

class UserPINSerializer(serializers.ModelSerializer):
    pin = serializers.CharField(write_only=True, min_length=4, max_length=4)

    class Meta:
        model = UserPIN
        fields = ['pin']

    def create(self, validated_data):
        user = self.context['request'].user
        pin_hash = make_password(validated_data['pin'])
        return UserPIN.objects.create(user=user, pin_hash=pin_hash)

    def update(self, instance, validated_data):
        instance.pin_hash = make_password(validated_data['pin'])
        instance.save()
        return instance

from rest_framework import serializers
from users.models import User ,FAQ

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['full_name', 'profile_image']

from rest_framework import serializers
from .models import NotificationPreference

# users/serializers.py
from rest_framework import serializers
from .models import NotificationPreference

class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = [
            'allow_notifications',
            'email_notifications',
            'order_notifications',
            'general_notifications'
        ]


# serializers.py
class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer']

from rest_framework import serializers
from .models import Message
class MessageSerializer(serializers.ModelSerializer):
    sender_type = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ['id', 'chat', 'sender', 'content', 'timestamp', 'sender_type']

    def get_sender_type(self, obj):
        if obj.sender == obj.chat.user:
            return 'customer'
        else:
            return 'support'
