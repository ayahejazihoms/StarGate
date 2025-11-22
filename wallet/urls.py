from django.urls import path
from .views import WalletOverviewView , WalletTopUpAmountView , WalletTopUpMethodView ,ConfirmTopUpWithPINView

urlpatterns = [
    path('overview/', WalletOverviewView.as_view(), name='wallet-overview'),
    path('topupamount/',WalletTopUpAmountView.as_view(), name='wallet-topup'),
    path('topupmethod/',WalletTopUpMethodView.as_view(), name='wallet-method'),
     path('<int:topup_id>/confirm/', ConfirmTopUpWithPINView.as_view(), name='wallet-confirm'),

]
