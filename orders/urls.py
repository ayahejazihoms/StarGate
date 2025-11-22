from django.urls import path
from .views import  ProcessPaymentView , OrderListView ,OrderDetailView ,UpdateOrderStatusView , MarkOrderAsShippedView,AddMultipleToCartView ,CartDetailView ,UpdateCartItemQuantityView ,DeleteCartItemView ,CheckoutView,SelectPaymentMethodView
from .views import CheckoutReviewView , OrderListByStatusView,create_branch_user,create_branch_with_user , company_dashboard , branch_dashboard,update_order_status ,TrackOrderDetailView ,  CancelOrderView

urlpatterns = [
    path('orders/', OrderListView.as_view(), name='order-list'),
    path('<int:order_id>/details/', OrderDetailView.as_view(), name='order-detail'),
    path('<int:order_id>/update-status/', UpdateOrderStatusView.as_view(), name='update-order-status'),
    path('<int:order_id>/mark-shipped/', MarkOrderAsShippedView.as_view(), name='mark-order-shipped'),
      path('cart/add-multiple/', AddMultipleToCartView.as_view(), name='add-multiple-to-cart'),
        path('cart/', CartDetailView.as_view(), name='cart-detail'),
     path('cart/item/<int:item_id>/update/', UpdateCartItemQuantityView.as_view(), name='update-cart-item'),
     path('cart/item/<int:item_id>/delete/', DeleteCartItemView.as_view(), name='delete-cart-item'),
      path('checkout/', CheckoutView.as_view(), name='checkout'),
     path('checkout/<int:order_id>/payment/', SelectPaymentMethodView.as_view(), name='select-payment-method'),
         path('<int:order_id>/process-payment/', ProcessPaymentView.as_view(), name='process-payment'),
           path('<int:order_id>/checkout-review/', CheckoutReviewView.as_view(), name='checkout-review'),
             path('list/',  OrderListByStatusView.as_view(), name='order-listt'),
             path('branches/create-user/', create_branch_user),
             path('company/create-branch-with-user/', create_branch_with_user),
             path('company/dashboard/', company_dashboard, name='company-dashboard'),
              path('branch/dashboard/', branch_dashboard, name='branch-dashboard'),
                  path('update-status/<int:order_id>/', update_order_status, name='update-order-status'),
                      path('<int:order_id>/tracking/', TrackOrderDetailView.as_view(), name='order-tracking'),
                      path('<int:order_id>/cancel/', CancelOrderView.as_view(), name='cancel-order'),
            
             
]
