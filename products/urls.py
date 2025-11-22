# products/urls.py
from django.urls import path
from .views import AddProductView ,ProductAttributesView ,ProductImageUploadView
from .views import ProductViewSet, ToggleProductVisibilityView , OfferDisplayAPIView  , MainCategoriesAPIView ,  ProductsByMainCategoryView ,most_popular_products ,product_detail ,add_product_variants,CalculatePriceView
from rest_framework.routers import DefaultRouter

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProductViewSet, AddProductView, ProductAttributesView, add_product_variants,
    ProductImageUploadView, ToggleProductVisibilityView, OfferDisplayAPIView,
    MainCategoriesAPIView, ProductsByMainCategoryView, most_popular_products,
    product_detail, CalculatePriceView, WishlistViewSet ,AddToWishlistView ,RemoveFromWishlistView, AddOfferView)

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')  # ← تعديل هنا
router.register(r'wishlist', WishlistViewSet, basename='wishlist')  # ← يبقى كما هو

urlpatterns = [
    path('create/', AddProductView.as_view(), name='add-product'),
    path('<int:product_id>/attributes/', ProductAttributesView.as_view(), name='product-attributes'),
    path('add-variants/', add_product_variants),
    path('<int:product_id>/images/', ProductImageUploadView.as_view(), name='product-images'),
    path('<int:pk>/toggle-visibility/', ToggleProductVisibilityView.as_view(), name='toggle-product-visibility'),
    path('promotions/', OfferDisplayAPIView.as_view(), name='promotions-list'),
    path('categories/', MainCategoriesAPIView.as_view(), name='main-categories'),
    path('main-category/<int:category_id>/', ProductsByMainCategoryView.as_view(), name='products-by-main-category'),
    path('popular/', most_popular_products),
    path('products/<int:pk>/', product_detail),
    path('calculate-price/', CalculatePriceView.as_view(), name='calculate-price'),
    path('wishlist/add/', AddToWishlistView.as_view(), name='add-to-wishlist'),
        path('wishlist/remove/<int:product_id>/', RemoveFromWishlistView.as_view(), name='remove-from-wishlist'),
        path('offers/add/', AddOfferView.as_view(), name='add-offer'),
] + router.urls

