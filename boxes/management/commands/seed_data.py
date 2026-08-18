from django.core.management.base import BaseCommand

from boxes.models import Box, Product


class Command(BaseCommand):
    help = "Populate the database with sample products and boxes for manual testing."

    def handle(self, *args, **options):
        Box.objects.all().delete()
        Product.objects.all().delete()

        boxes = [
            dict(name="Small", internal_length_cm=15, internal_width_cm=15, internal_height_cm=10, max_weight_g=2000, cost=20),
            dict(name="Medium", internal_length_cm=30, internal_width_cm=25, internal_height_cm=20, max_weight_g=8000, cost=35),
            dict(name="Large", internal_length_cm=50, internal_width_cm=40, internal_height_cm=35, max_weight_g=20000, cost=60),
            dict(name="Extra Large", internal_length_cm=70, internal_width_cm=60, internal_height_cm=50, max_weight_g=40000, cost=95),
        ]
        for b in boxes:
            Box.objects.create(**b)

        products = [
            dict(name="Phone Case", length_cm=12, width_cm=7, height_cm=1, weight_g=50),
            dict(name="Novel (Book)", length_cm=20, width_cm=13, height_cm=3, weight_g=300),
            dict(name="Coffee Mug", length_cm=12, width_cm=9, height_cm=9, weight_g=350),
            dict(name="Running Shoes", length_cm=32, width_cm=20, height_cm=12, weight_g=900),
            dict(name="Desk Lamp", length_cm=45, width_cm=15, height_cm=15, weight_g=1500),
            dict(name="Office Chair", length_cm=65, width_cm=55, height_cm=45, weight_g=12000),
        ]
        for p in products:
            Product.objects.create(**p)

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(boxes)} boxes and {len(products)} products."
        ))
