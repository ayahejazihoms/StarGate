# store/urls.py
from django.urls import path
from .views import CreateStoreView ,MerchantDashboardView,MerchantProfileView , UpdateStoreProfileView

urlpatterns = [
    path('create/', CreateStoreView.as_view(), name='create-store'),
   path('dashboard/', MerchantDashboardView.as_view(), name='merchant-dashboard'),
    path('profile/', MerchantProfileView.as_view(), name='merchant-profile'),
      path('profile/update/', UpdateStoreProfileView.as_view(), name='update-store-profile'),
 
]
