from django.urls import path
from .views import   UserProfileView,  EnableFingerprintView , SetOrUpdatePINView, RegisterView,LoginView , ForgotPasswordView , VerifyOTPView ,ResetPasswordView , ChooseAccountTypeView, UpdateShopperProfileView
from .views import EditProfileView , ChangePasswordView,ChangeLanguageView,NotificationSettingsView,LogoutView ,FAQListView ,FAQSearchView ,EmailSupportView ,SendMessageView,StartChatView , ChatMessagesView
urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
       path('forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
        path('VerifyOTPView/', VerifyOTPView.as_view(), name='forgot-password'),
          path('ResetPasswordView/', ResetPasswordView.as_view(), name='forgot-password'),
          path('choose-account-type/', ChooseAccountTypeView.as_view(), name='choose-account-type'), 
          path('shopper/profile/update/', UpdateShopperProfileView.as_view(), name='update-shopper-profile'),
         path('set-pin/', SetOrUpdatePINView.as_view(), name='set-user-pin'),
         path('enable-fingerprint/', EnableFingerprintView.as_view(), name='enable-fingerprint'),
          path('profile/', UserProfileView.as_view(), name='user-profile'), 
              path('profile/', UserProfileView.as_view(), name='profile'),
        path('profile/edit/', EditProfileView.as_view(), name='edit-profile'),
          path('profile/change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('profile/language/', ChangeLanguageView.as_view(), name='change-language'),
    path('profile/notifications/', NotificationSettingsView.as_view(), name='notifications'),
    path('logout/', LogoutView.as_view(), name='logout'),
      path('support/faqs/', FAQListView.as_view(), name='faq-list'),
    path('support/faqs/search/', FAQSearchView.as_view(), name='faq-search'),
    path('support/email/', EmailSupportView.as_view(), name='email-support'),
    path('support/chat/start/', StartChatView.as_view(), name='start-chat'),
    path('support/chat/send/', SendMessageView.as_view(), name='send-message'),
     path('support/chat/<int:chat_id>/messages/', ChatMessagesView.as_view(), name='chat-messages'),

 

        
        
]

