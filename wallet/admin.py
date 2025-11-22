from django.contrib import admin
from .models import Wallet, WalletCard, WalletTopUp, WalletTransaction

admin.site.register(Wallet)
admin.site.register(WalletCard)
admin.site.register(WalletTopUp)
admin.site.register(WalletTransaction)
