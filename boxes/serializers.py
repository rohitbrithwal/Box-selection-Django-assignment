from rest_framework import serializers

from .models import Box, Order, OrderItem, Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "length_cm", "width_cm", "height_cm", "weight_g"]


class BoxSerializer(serializers.ModelSerializer):
    class Meta:
        model = Box
        fields = [
            "id", "name", "internal_length_cm", "internal_width_cm",
            "internal_height_cm", "max_weight_g", "cost",
        ]


class OrderItemInputSerializer(serializers.Serializer):
    """Input shape for the recommend-box endpoint: {product_id, quantity}."""
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)


class RecommendBoxRequestSerializer(serializers.Serializer):
    items = OrderItemInputSerializer(many=True)


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product", "quantity"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ["id", "created_at", "items"]
