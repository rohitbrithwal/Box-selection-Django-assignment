from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from .models import Box, Order, OrderItem, Product
from .services import OrderLine, recommend_box_for_items, recommend_box_for_order


def make_box(name="Box", l=30, w=30, h=30, max_weight=10000, cost=10):
    return Box.objects.create(
        name=name, internal_length_cm=l, internal_width_cm=w,
        internal_height_cm=h, max_weight_g=max_weight, cost=cost,
    )


def make_product(name="Product", l=10, w=10, h=10, weight=100):
    return Product.objects.create(
        name=name, length_cm=l, width_cm=w, height_cm=h, weight_g=weight,
    )


class BoxFitLogicTests(TestCase):
    """Unit tests directly on Box.can_contain_single_item — the rotation-aware
    single-item fit check."""

    def test_product_fits_when_dimensions_smaller(self):
        box = make_box(l=20, w=20, h=20)
        product = make_product(l=10, w=10, h=10)
        self.assertTrue(box.can_contain_single_item(product))

    def test_product_fits_exactly(self):
        box = make_box(l=20, w=20, h=20)
        product = make_product(l=20, w=20, h=20)
        self.assertTrue(box.can_contain_single_item(product))

    def test_product_too_large_rejected(self):
        box = make_box(l=20, w=20, h=20)
        product = make_product(l=25, w=10, h=10)
        self.assertFalse(box.can_contain_single_item(product))

    def test_product_fits_via_rotation(self):
        # Product is long and thin (30x5x5); box is a short wide box (10x10x30).
        # Sorted dims: product=[5,5,30], box=[10,10,30] -> fits when rotated.
        box = make_box(l=10, w=10, h=30)
        product = make_product(l=30, w=5, h=5)
        self.assertTrue(box.can_contain_single_item(product))


class RecommendBoxServiceTests(TestCase):
    """Tests on the recommendation algorithm itself, independent of the API."""

    def setUp(self):
        self.small = make_box(name="Small", l=15, w=15, h=10, max_weight=2000, cost=20)
        self.medium = make_box(name="Medium", l=30, w=25, h=20, max_weight=8000, cost=35)
        self.large = make_box(name="Large", l=50, w=40, h=35, max_weight=20000, cost=60)

    def test_picks_cheapest_box_that_fits(self):
        product = make_product(name="Mug", l=10, w=9, h=9, weight=300)
        result = recommend_box_for_items(
            [OrderLine(product, 1)],
            boxes=[self.small, self.medium, self.large],
        )
        self.assertTrue(result.success)
        self.assertEqual(result.box, self.small)

    def test_skips_boxes_that_are_individually_too_small(self):
        # Doesn't fit Small (10cm max dim) or Medium (30cm max) but fits Large.
        product = make_product(name="Lamp", l=45, w=15, h=15, weight=1500)
        result = recommend_box_for_items(
            [OrderLine(product, 1)],
            boxes=[self.small, self.medium, self.large],
        )
        self.assertTrue(result.success)
        self.assertEqual(result.box, self.large)

    def test_no_box_fits_returns_failure_with_reasons(self):
        product = make_product(name="Wardrobe", l=200, w=100, h=100, weight=500)
        result = recommend_box_for_items(
            [OrderLine(product, 1)],
            boxes=[self.small, self.medium, self.large],
        )
        self.assertFalse(result.success)
        self.assertEqual(len(result.rejected_boxes), 3)

    def test_weight_capacity_enforced_even_if_dimensions_fit(self):
        # Small enough to fit any box by size, but too heavy for Small/Medium.
        product = make_product(name="Dense Block", l=10, w=10, h=10, weight=9000)
        result = recommend_box_for_items(
            [OrderLine(product, 1)],
            boxes=[self.small, self.medium, self.large],
        )
        self.assertTrue(result.success)
        self.assertEqual(result.box, self.large)

    def test_multiple_items_total_volume_considered(self):
        # Many small items whose combined volume exceeds Small's usable volume,
        # even though each one individually fits Small.
        product = make_product(name="Coaster", l=9, w=9, h=2, weight=50)
        result = recommend_box_for_items(
            [OrderLine(product, 20)],
            boxes=[self.small, self.medium, self.large],
        )
        self.assertTrue(result.success)
        self.assertIn(result.box, [self.medium, self.large])

    def test_empty_order_returns_failure(self):
        result = recommend_box_for_items([], boxes=[self.small])
        self.assertFalse(result.success)

    def test_no_boxes_configured_returns_failure(self):
        product = make_product()
        result = recommend_box_for_items([OrderLine(product, 1)], boxes=[])
        self.assertFalse(result.success)

    def test_recommend_box_for_persisted_order(self):
        product = make_product(name="Mug", l=10, w=9, h=9, weight=300)
        order = Order.objects.create()
        OrderItem.objects.create(order=order, product=product, quantity=2)
        result = recommend_box_for_order(order)
        self.assertTrue(result.success)


class RecommendBoxAPITests(TestCase):
    """End-to-end tests through the REST API."""

    def setUp(self):
        self.client = APIClient()
        self.box = make_box(name="Medium", l=30, w=25, h=20, max_weight=8000, cost=35)
        self.product = make_product(name="Mug", l=10, w=9, h=9, weight=300)

    def test_recommend_box_endpoint_success(self):
        response = self.client.post(
            "/api/recommend-box/",
            {"items": [{"product_id": self.product.id, "quantity": 2}]},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["recommended_box"]["name"], "Medium")

    def test_recommend_box_endpoint_no_fit(self):
        oversized = make_product(name="Wardrobe", l=200, w=100, h=100, weight=500)
        response = self.client.post(
            "/api/recommend-box/",
            {"items": [{"product_id": oversized.id, "quantity": 1}]},
            format="json",
        )
        self.assertEqual(response.status_code, 422)
        self.assertIsNone(response.data["recommended_box"])

    def test_recommend_box_endpoint_invalid_product(self):
        response = self.client.post(
            "/api/recommend-box/",
            {"items": [{"product_id": 9999, "quantity": 1}]},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_recommend_box_for_order_endpoint(self):
        order = Order.objects.create()
        OrderItem.objects.create(order=order, product=self.product, quantity=1)
        response = self.client.get(f"/api/orders/{order.id}/recommend-box/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["recommended_box"]["name"], "Medium")

    def test_product_and_box_list_endpoints(self):
        self.assertEqual(self.client.get("/api/products/").status_code, 200)
        self.assertEqual(self.client.get("/api/boxes/").status_code, 200)
