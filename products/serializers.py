from rest_framework import serializers
from .models import Product, ProductImage, Category

class ProductCreateSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(write_only=True, required=False)

    class Meta:
        model = Product
        fields = ['name', 'original_price', 'description', 'category', 'image']

    def create(self, validated_data):
        image = validated_data.pop('image', None)
        store = self.context.get('store')
        product = Product.objects.create(store=store, **validated_data)

        if image:
            ProductImage.objects.create(product=product, image=image)

        return product  




from rest_framework import serializers
from .models import Product, Color, Size, ProductImage

class ProductAttributeSerializer(serializers.Serializer):
    colors = serializers.ListField(child=serializers.IntegerField(), required=False)
    new_colors = serializers.ListField(child=serializers.CharField(), required=False)
    sizes = serializers.ListField(child=serializers.IntegerField(), required=False)

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['image']

class ColorCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = ['id', 'name']


from rest_framework import serializers
from .models import Product

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'
        read_only_fields = ['store', 'created_at']

from rest_framework import serializers
from .models import Offer

class OfferDisplaySerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    store_name = serializers.CharField(source='store.name', read_only=True)

    class Meta:
        model = Offer
        fields = [
            'title',
            'description',
            'discount_value',
            'image_url',
            'store_name'  # إذا كنت تريد عرضه في الواجهة
        ]

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None


# products/serializers.py
from rest_framework import serializers
from products.models import Category

class CategorySerializer(serializers.ModelSerializer):
    icon_url = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'icon_url']

    def get_icon_url(self, obj):
        request = self.context.get('request')
        if obj.icon and request:
            return request.build_absolute_uri(obj.icon.url)
        return None


# products/serializers.py
from rest_framework import serializers
from products.models import Product, ProductImage

class ProductListSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'original_price',
            'sold_count',
            'rating',
            'rating_count',
            'image_url'
        ]

    def get_image_url(self, obj):
        request = self.context.get('request')
        first_image = obj.images.first()
        if first_image and request:
            return request.build_absolute_uri(first_image.image.url)
        return None



from rest_framework import serializers
from .models import Product, ProductImage, Color, Size, Offer

from rest_framework import serializers
from .models import Product, ProductImage, ProductVariant

class ProductVariantSerializer(serializers.ModelSerializer):
    color = serializers.StringRelatedField()
    size = serializers.StringRelatedField()

    class Meta:
        model = ProductVariant
        fields = ['color', 'size', 'quantity']

class ProductDetailSerializer(serializers.ModelSerializer):
    images = serializers.SerializerMethodField()
    store_name = serializers.CharField(source='store.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    colors = serializers.StringRelatedField(many=True)
    sizes = serializers.StringRelatedField(many=True)
    offers = serializers.StringRelatedField(many=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    available_sizes = serializers.SerializerMethodField()
    available_colors = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'original_price',
            'description',
            'rating',
            'rating_count',
            'colors',
            'sizes',
            'images',
            'offers',
            'store_name',
            'category_name',
            'variants',
            'available_sizes',
            'available_colors'
        ]

    def get_images(self, obj):
        request = self.context.get('request')
        if not request:
            return []
        return [
            request.build_absolute_uri(img.image.url)
            for img in obj.images.all()
            if img.image
        ]

    def get_available_sizes(self, obj):
        return obj.variants.filter(quantity__gt=0).values_list('size__name', flat=True).distinct()

    def get_available_colors(self, obj):
        return obj.variants.filter(quantity__gt=0).values_list('color__name', flat=True).distinct()

from rest_framework import serializers
from .models import WishlistItem, Product

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'original_price', 'image', 'rating', 'sold_count']

class WishlistItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer()

    class Meta:
        model = WishlistItem
        fields = ['id', 'product', 'added_at']

# products/serializers.py
from rest_framework import serializers
from .models import WishlistItem, Product

class WishlistCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = WishlistItem
        fields = ['product']

    def create(self, validated_data):
        user = self.context['request'].user
        product = validated_data['product']
        wishlist_item, created = WishlistItem.objects.get_or_create(user=user, product=product)
        return wishlist_item


# products/serializers.py
from rest_framework import serializers
from .models import Offer, Product

class OfferCreateSerializer(serializers.ModelSerializer):
    products = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), many=True)

    class Meta:
        model = Offer
        fields = [
            'title', 'description', 'discount_type', 'discount_value',
            'start_date', 'end_date', 'is_active', 'products', 'store', 'image'
        ]
