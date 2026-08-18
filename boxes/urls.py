from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("products", views.ProductViewSet, basename="product")
router.register("boxes", views.BoxViewSet, basename="box")
router.register("orders", views.OrderViewSet, basename="order")

urlpatterns = [
    path("", include(router.urls)),
    path("recommend-box/", views.recommend_box, name="recommend-box"),
    path("orders/<int:order_id>/recommend-box/", views.recommend_box_for_existing_order, name="order-recommend-box"),
]
