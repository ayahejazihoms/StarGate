from django.contrib import admin
from mptt.admin import DraggableMPTTAdmin
from .models import Product  , ProductImage , Category , Color, Size,Offer ,ProductVariant  ,WishlistItem


admin.site.register(Product)

admin.site.register(ProductImage)
admin.site.register(Category, DraggableMPTTAdmin)
admin.site.register(Color)
admin.site.register(Size)
admin.site.register(Offer)
admin.site.register(ProductVariant)
admin.site.register( WishlistItem)


