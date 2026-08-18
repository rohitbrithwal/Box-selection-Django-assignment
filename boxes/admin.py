from django.contrib import admin

from .models import Box, Order, OrderItem, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "length_cm", "width_cm", "height_cm", "weight_g"]
    search_fields = ["name"]


@admin.register(Box)
class BoxAdmin(admin.ModelAdmin):
    list_display = [
        "name", "internal_length_cm", "internal_width_cm",
        "internal_height_cm", "max_weight_g", "cost",
    ]
    search_fields = ["name"]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "created_at", "total_weight_g", "total_volume_cm3"]
    inlines = [OrderItemInline]
