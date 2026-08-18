# AI-Assisted Box Selection System

A small Django + Django REST Framework service that recommends the
cheapest shipping box that can hold a given order.

## Problem recap

Each **Product** has L/W/H (cm) and weight (g). Each **Box** has
internal L/W/H (cm), a max weight capacity (g), and a cost. Given an
order (a list of products + quantities), recommend the box the
warehouse should use.

## Design / algorithm

True 3D bin-packing (fitting many differently-shaped items optimally
into a box) is NP-hard and out of scope for this assignment, so a
documented, defensible heuristic is used instead (`boxes/services.py`):

1. **Individual fit check (hard constraint).** Every product in the
   order must fit inside the box *by itself*, with rotation allowed
   (dimensions are compared sorted ascending, so a `30x5x5` item can go
   into a `10x10x30` box). If any single item can't physically fit,
   the box is rejected outright.
2. **Weight capacity.** Total order weight must be ≤ the box's max
   weight.
3. **Usable volume capacity.** Total item volume must be ≤ the box's
   internal volume × a `fill_efficiency` factor (default `0.85`), to
   account for real-world wasted space when packing irregular items.

Among all boxes that pass all three checks, the **cheapest** is
recommended; ties are broken by smallest volume (least wasted space).

This is intentionally simple and stated as an assumption — a
production system might instead use a real 3D bin-packing library, or
route more precise packing to a human for edge cases.

## Project layout

```
box_selector/       Django project settings/urls
boxes/
  models.py          Product, Box, Order, OrderItem
  services.py         recommend_box_for_items() — the core algorithm
  views.py / urls.py  REST API
  serializers.py
  admin.py
  tests.py            Unit + API tests
  management/commands/seed_data.py   sample data for manual testing
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_data      # optional: sample products & boxes
python manage.py createsuperuser  # optional: to use /admin/
python manage.py runserver
```

## Running tests

```bash
python manage.py test -v 2
```

See `TEST_OUTPUT.md` for how to record real output, and
`.github/workflows/tests.yml` for CI that runs the suite on every push.

## API

### `POST /api/recommend-box/`

Request:
```json
{
  "items": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 3, "quantity": 1}
  ]
}
```

Success response (`200`):
```json
{
  "recommended_box": {"id": 2, "name": "Medium", "...": "..."},
  "reason": "Selected cheapest box that fits (cost=35).",
  "rejected_boxes": [
    {"box": "Small", "reason": "Total item volume ... exceeds usable box volume ..."}
  ]
}
```

No fit (`422`):
```json
{
  "recommended_box": null,
  "reason": "No box can fit this order.",
  "rejected_boxes": [ "..." ]
}
```

### `GET /api/orders/<id>/recommend-box/`
Same response shape, for an order already saved in the DB.

### `GET /api/products/`, `GET /api/boxes/`, `GET /api/orders/`
Read-only listing endpoints (mainly for debugging/inspection).

### `/admin/`
Standard Django admin for managing Products, Boxes, and Orders/OrderItems.

## Assumptions made

- Units: centimetres for dimensions, grams for weight — chosen so all
  fields can be plain decimals without float rounding issues.
- Rotation is allowed when checking if a product fits a box, but only
  as a whole unit (no diagonal packing).
- `fill_efficiency` (default 0.85) is a global constant, not
  per-box/per-product — a reasonable simplification for this scope.
- If no box fits, the API returns `422` with the per-box rejection
  reasons rather than silently picking an oversized/undersized box.


