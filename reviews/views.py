from rest_framework import viewsets, permissions
from rest_framework.exceptions import ValidationError
from .models import ProductReview
from .serializers import ProductReviewSerializer

class ProductReviewViewSet(viewsets.ModelViewSet):
    queryset = ProductReview.objects.all()
    serializer_class = ProductReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        product = serializer.validated_data['product']
        user = self.request.user

        if ProductReview.objects.filter(product=product, user=user).exists():
            raise ValidationError("لقد قمت بتقييم هذا المنتج مسبقًا.")

        serializer.save(user=user)
