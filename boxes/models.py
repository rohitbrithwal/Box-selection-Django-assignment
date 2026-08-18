from django.db import models


class Product(models.Model):
    """A sellable product with physical dimensions and weight.

    Dimensions are stored in centimetres and weight in grams so that
    everything can be an integer/decimal without unit-conversion bugs.
    """

    name = models.CharField(max_length=255)
    length_cm = models.DecimalField(max_digits=8, decimal_places=2)
    width_cm = models.DecimalField(max_digits=8, decimal_places=2)
    height_cm = models.DecimalField(max_digits=8, decimal_places=2)
    weight_g = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name

    @property
    def volume_cm3(self):
        return self.length_cm * self.width_cm * self.height_cm

    @property
    def sorted_dims(self):
        """Dimensions sorted ascending — makes fit-checks rotation-agnostic."""
        return sorted([self.length_cm, self.width_cm, self.height_cm])


class Box(models.Model):
    """A shipping box the warehouse can pack an order into."""

    name = models.CharField(max_length=255)
    internal_length_cm = models.DecimalField(max_digits=8, decimal_places=2)
    internal_width_cm = models.DecimalField(max_digits=8, decimal_places=2)
    internal_height_cm = models.DecimalField(max_digits=8, decimal_places=2)
    max_weight_g = models.DecimalField(max_digits=10, decimal_places=2)
    cost = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        ordering = ["cost"]

    def __str__(self):
        return self.name

    @property
    def volume_cm3(self):
        return self.internal_length_cm * self.internal_width_cm * self.internal_height_cm

    @property
    def sorted_dims(self):
        return sorted([self.internal_length_cm, self.internal_width_cm, self.internal_height_cm])

    def can_contain_single_item(self, product: "Product") -> bool:
        """Can this box, on its own, physically hold one unit of `product`?

        Compares sorted dimensions so the product can be rotated to fit
        (e.g. a 30x10x10 product fits a 10x10x30 box).
        """
        box_dims = self.sorted_dims
        prod_dims = product.sorted_dims
        return all(p <= b for p, b in zip(prod_dims, box_dims))


class Order(models.Model):
    """A customer order made up of one or more order items."""

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.pk}"

    @property
    def total_weight_g(self):
        return sum(item.total_weight_g for item in self.items.all())

    @property
    def total_volume_cm3(self):
        return sum(item.total_volume_cm3 for item in self.items.all())


class OrderItem(models.Model):
    """A (product, quantity) line within an order."""

    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def total_weight_g(self):
        return self.product.weight_g * self.quantity

    @property
    def total_volume_cm3(self):
        return self.product.volume_cm3 * self.quantity
