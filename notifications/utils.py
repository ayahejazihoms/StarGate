import os
import json
import requests
from django.conf import settings
from google.oauth2 import service_account
from google.auth.transport.requests import Request

def send_push_notification_v1(token, title, body):
    # تحديد المسار الصحيح لملف firebase.json داخل مجلد firebasee باستخدام BASE_DIR من إعدادات Django
    firebase_path = os.path.join(settings.BASE_DIR, 'firebasee', 'firebase.json')

    # تحميل بيانات المصادقة من ملف الخدمة
    credentials = service_account.Credentials.from_service_account_file(
        firebase_path,
        scopes=['https://www.googleapis.com/auth/firebase.messaging']
    )

    # توليد رمز الوصول (access token)
    credentials.refresh(Request())
    access_token = credentials.token

    # إعدادات الطلب
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json; UTF-8',
    }

    # محتوى الإشعار
    payload = {
        "message": {
            "token": token,
            "notification": {
                "title": title,
                "body": body
            }
        }
    }

    # إرسال الطلب إلى FCM API v1
    response = requests.post(
        'https://fcm.googleapis.com/v1/projects/e-commerce-platforms-fab68/messages:send',
        headers=headers,
        data=json.dumps(payload)
    )

    # معالجة الاستجابة
    try:
        return response.json()
    except ValueError:
        return {
            'error': 'الاستجابة غير صالحة كـ JSON',
            'response_text': response.text
        }
