"""
Core box-selection logic.

Design decision / assumption (documented here on purpose so it's easy
to defend in an interview): true 3D bin-packing of many differently
shaped products into one box is NP-hard and overkill for this
assignment. Instead we use a defensible heuristic with two checks:

1. HARD constraint — every individual product in the order must be
   able to physically fit inside the box on its own (rotation
   allowed, via sorted-dimension comparison). If even one unit can't
   fit inside a box by itself, that box is rejected outright,
   regardless of how much spare volume it has.

2. CAPACITY constraint — the box's internal volume must be >= the sum
   of the volumes of every item in the order, and the box's max
   weight must be >= the total order weight. This is an approximation
   (real packing has wasted space), so we apply a configurable
   `fill_efficiency` factor (default 0.85) to be conservative — i.e.
   we assume only 85% of a box's stated volume is actually usable
   once you account for irregular stacking.

Among all boxes that pass both checks, we recommend the cheapest one;
ties are broken by smallest volume (less wasted space).
"""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Iterable, List, Optional

from .models import Box, Order, Product


DEFAULT_FILL_EFFICIENCY = Decimal("0.85")


@dataclass
class BoxRecommendation:
    box: Optional[Box]
    reason: str
    rejected_boxes: List[dict] = field(default_factory=list)

    @property
    def success(self) -> bool:
        return self.box is not None


class OrderLine:
    """Lightweight (product, quantity) pair usable without hitting the DB.

    Lets the recommendation function be tested / used with plain
    Product instances and quantities, not just persisted Order objects.
    """

    def __init__(self, product: Product, quantity: int = 1):
        self.product = product
        self.quantity = quantity

    @property
    def total_weight_g(self):
        return self.product.weight_g * self.quantity

    @property
    def total_volume_cm3(self):
        return self.product.volume_cm3 * self.quantity


def recommend_box_for_items(
    items: Iterable[OrderLine],
    boxes: Optional[Iterable[Box]] = None,
    fill_efficiency: Decimal = DEFAULT_FILL_EFFICIENCY,
) -> BoxRecommendation:
    """Return the cheapest Box that can hold all `items`, or explain why none can.

    `items` is an iterable of OrderLine (product + quantity).
    `boxes` defaults to every Box in the DB if not supplied.
    """
    items = list(items)
    if not items:
        return BoxRecommendation(box=None, reason="Order has no items.")

    if boxes is None:
        boxes = Box.objects.all()
    boxes = list(boxes)

    if not boxes:
        return BoxRecommendation(box=None, reason="No boxes are configured in the system.")

    total_weight = sum(item.total_weight_g for item in items)
    total_volume = sum(item.total_volume_cm3 for item in items)

    candidates = []
    rejected = []

    for box in boxes:
        usable_volume = box.volume_cm3 * fill_efficiency

        # Check 1: every product must individually fit inside the box.
        oversized_products = [
            item.product.name for item in items
            if not box.can_contain_single_item(item.product)
        ]
        if oversized_products:
            rejected.append({
                "box": box.name,
                "reason": f"Item(s) too large to fit even alone: {', '.join(sorted(set(oversized_products)))}",
            })
            continue

        # Check 2: weight capacity.
        if total_weight > box.max_weight_g:
            rejected.append({
                "box": box.name,
                "reason": f"Total weight {total_weight}g exceeds box capacity {box.max_weight_g}g",
            })
            continue

        # Check 3: usable volume capacity.
        if total_volume > usable_volume:
            rejected.append({
                "box": box.name,
                "reason": (
                    f"Total item volume {total_volume}cm3 exceeds usable box "
                    f"volume {usable_volume}cm3 (at {fill_efficiency * 100}% fill efficiency)"
                ),
            })
            continue

        candidates.append(box)

    if not candidates:
        return BoxRecommendation(
            box=None,
            reason="No box can fit this order.",
            rejected_boxes=rejected,
        )

    # Cheapest first; tie-break on smallest volume (least wasted space).
    best = sorted(candidates, key=lambda b: (b.cost, b.volume_cm3))[0]

    return BoxRecommendation(
        box=best,
        reason=f"Selected cheapest box that fits (cost={best.cost}).",
        rejected_boxes=rejected,
    )


def recommend_box_for_order(order: Order, fill_efficiency: Decimal = DEFAULT_FILL_EFFICIENCY) -> BoxRecommendation:
    """Convenience wrapper for a persisted Order instance."""
    lines = [OrderLine(item.product, item.quantity) for item in order.items.select_related("product").all()]
    return recommend_box_for_items(lines, fill_efficiency=fill_efficiency)
