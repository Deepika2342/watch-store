from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Brand, Product, ProductImage, Review


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 2
    fields = ["image", "image_url", "alt_text", "is_primary", "display_order", "preview"]
    readonly_fields = ["preview"]

    def preview(self, instance):
        url = instance.url
        if url:
            return format_html(
                '<img src="{}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 6px; border: 1px solid #ccc;" />',
                url,
            )
        return "-"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "gender_target", "slug", "is_active", "created_at"]
    list_filter = ["gender_target", "is_active"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ["name", "country_of_origin", "is_featured", "slug"]
    list_filter = ["is_featured", "country_of_origin"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        "thumbnail",
        "title",
        "brand",
        "gender",
        "price",
        "discount_price",
        "stock_quantity",
        "movement_type",
        "is_featured",
        "is_in_stock",
        "is_active",
    ]
    list_filter = [
        "gender",
        "movement_type",
        "brand",
        "category",
        "is_featured",
        "is_new_arrival",
        "is_in_stock",
        "is_active",
    ]
    search_fields = ["title", "sku", "brand__name", "category__name", "description"]
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProductImageInline]
    list_editable = ["price", "discount_price", "stock_quantity", "is_featured", "is_active"]
    fieldsets = (
        (
            "Basic Information",
            {
                "fields": (
                    "title",
                    "slug",
                    "sku",
                    "brand",
                    "category",
                    "gender",
                    "short_description",
                    "description",
                )
            },
        ),
        (
            "Pricing & Inventory",
            {
                "fields": (
                    "price",
                    "discount_price",
                    "stock_quantity",
                    "is_in_stock",
                    "is_featured",
                    "is_new_arrival",
                    "is_active",
                )
            },
        ),
        (
            "Watch Specifications",
            {
                "fields": (
                    "movement_type",
                    "case_material",
                    "case_diameter_mm",
                    "dial_color",
                    "strap_material",
                    "strap_color",
                    "water_resistance_atm",
                    "glass_material",
                )
            },
        ),
    )

    def thumbnail(self, instance):
        url = instance.primary_image_url
        if url:
            return format_html(
                '<img src="{}" style="width: 48px; height: 48px; object-fit: cover; border-radius: 6px;" />',
                url,
            )
        return "No Image"

    thumbnail.short_description = "Watch"


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["product", "user", "rating", "headline", "is_verified_purchase", "created_at"]
    list_filter = ["rating", "is_verified_purchase", "created_at"]
    search_fields = ["product__title", "user__email", "headline", "comment"]
