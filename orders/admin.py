from django.contrib import admin
from .models import Address, Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ["product", "product_title_snapshot", "product_sku_snapshot", "unit_price_snapshot", "quantity", "line_total"]
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        "order_number",
        "customer_name",
        "customer_email",
        "total_amount",
        "status",
        "payment_method",
        "payment_status",
        "created_at",
    ]
    list_filter = ["status", "payment_method", "payment_status", "created_at"]
    search_fields = ["order_number", "customer_name", "customer_email", "customer_phone", "tracking_number"]
    list_editable = ["status", "payment_status"]
    inlines = [OrderItemInline]
    readonly_fields = ["order_number", "subtotal", "total_amount", "created_at", "updated_at"]


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ["full_name", "user", "city", "state", "postal_code", "is_default"]
    list_filter = ["city", "state", "is_default"]
    search_fields = ["full_name", "street_address", "city", "user__email"]
