from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet
from django.shortcuts import render

from .models import Box, Order, Product
from .serializers import (
    BoxSerializer,
    OrderSerializer,
    ProductSerializer,
    RecommendBoxRequestSerializer,
)
from .services import OrderLine, recommend_box_for_items, recommend_box_for_order


class ProductViewSet(ReadOnlyModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class BoxViewSet(ReadOnlyModelViewSet):
    queryset = Box.objects.all()
    serializer_class = BoxSerializer


class OrderViewSet(ReadOnlyModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer


def _format_recommendation(recommendation):
    if recommendation.success:
        return {
            "recommended_box": BoxSerializer(recommendation.box).data,
            "reason": recommendation.reason,
            "rejected_boxes": recommendation.rejected_boxes,
        }
    return {
        "recommended_box": None,
        "reason": recommendation.reason,
        "rejected_boxes": recommendation.rejected_boxes,
    }


@api_view(["POST"])
def recommend_box(request):
    """POST /api/recommend-box/

    Body: {"items": [{"product_id": 1, "quantity": 2}, ...]}
    Returns the cheapest box that fits, or an explanation of why none do.
    """
    serializer = RecommendBoxRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    lines = []
    for entry in serializer.validated_data["items"]:
        product = get_object_or_404(Product, pk=entry["product_id"])
        lines.append(OrderLine(product, entry["quantity"]))

    recommendation = recommend_box_for_items(lines)
    http_status = status.HTTP_200_OK if recommendation.success else status.HTTP_422_UNPROCESSABLE_ENTITY
    return Response(_format_recommendation(recommendation), status=http_status)


@api_view(["GET"])
def recommend_box_for_existing_order(request, order_id):
    """GET /api/orders/<order_id>/recommend-box/"""
    order = get_object_or_404(Order, pk=order_id)
    recommendation = recommend_box_for_order(order)
    http_status = status.HTTP_200_OK if recommendation.success else status.HTTP_422_UNPROCESSABLE_ENTITY
    return Response(_format_recommendation(recommendation), status=http_status)
def home(request):
    return render(request, "home.html")