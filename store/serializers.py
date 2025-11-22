# store/serializers.py
from rest_framework import serializers
from .models import Store
from .models import Store, StoreCategory


class StoreCreateSerializer(serializers.ModelSerializer):
    category = serializers.CharField()  # استبدال ForeignKey بـ CharField

    class Meta:
        model = Store
        fields = ['name', 'category', 'logo', 'description']

    def create(self, validated_data):
        category_name = validated_data.pop('category')
        category, _ = StoreCategory.objects.get_or_create(name=category_name)
        store = Store.objects.create(category=category, **validated_data)
        return store


from rest_framework import serializers
from .models import Store

class StoreUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = ['name', 'address', 'description', 'status']
