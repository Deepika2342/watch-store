from django.db import models
from django.conf import settings
from django.utils.text import slugify
from django.urls import reverse
from decimal import Decimal


class Category(models.Model):
    GENDER_TARGET_CHOICES = [
        ("MEN", "Men's Watches"),
        ("WOMEN", "Women's Watches"),
        ("UNISEX", "Unisex Watches"),
    ]

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    gender_target = models.CharField(
        max_length=10,
        choices=GENDER_TARGET_CHOICES,
        default="UNISEX",
    )
    description = models.TextField(blank=True)
    banner_image = models.ImageField(upload_to="categories/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_gender_target_display()})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    logo = models.ImageField(upload_to="brands/logos/", blank=True, null=True)
    country_of_origin = models.CharField(max_length=100, blank=True, default="Switzerland")
    description = models.TextField(blank=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    GENDER_CHOICES = [
        ("MEN", "Men"),
        ("WOMEN", "Women"),
        ("UNISEX", "Unisex"),
    ]

    MOVEMENT_CHOICES = [
        ("AUTOMATIC", "Automatic"),
        ("QUARTZ", "Quartz"),
        ("MECHANICAL", "Manual Mechanical"),
        ("SOLAR", "Solar Powered"),
        ("CHRONOGRAPH", "Chronograph Quartz"),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True, db_index=True)
    sku = models.CharField(max_length=50, unique=True, db_index=True)
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="products")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, db_index=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )
    stock_quantity = models.PositiveIntegerField(default=10)
    is_in_stock = models.BooleanField(default=True)

    # Technical Specifications
    movement_type = models.CharField(
        max_length=30,
        choices=MOVEMENT_CHOICES,
        default="AUTOMATIC",
    )
    case_material = models.CharField(max_length=80, default="316L Stainless Steel")
    case_diameter_mm = models.DecimalField(max_digits=4, decimal_places=1, default=40.0)
    dial_color = models.CharField(max_length=50, default="Black")
    strap_material = models.CharField(max_length=80, default="Genuine Leather")
    strap_color = models.CharField(max_length=50, default="Black")
    water_resistance_atm = models.PositiveIntegerField(
        default=5,
        help_text="Water resistance in ATM (e.g., 5 ATM = 50m)",
    )
    glass_material = models.CharField(max_length=80, default="Sapphire Crystal")

    # Content & Merchandising
    short_description = models.CharField(max_length=300, blank=True)
    description = models.TextField()
    is_featured = models.BooleanField(default=False, db_index=True)
    is_new_arrival = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["gender", "is_active"]),
            models.Index(fields=["price", "is_active"]),
            models.Index(fields=["movement_type", "is_active"]),
        ]

    def __str__(self):
        return f"{self.brand.name} {self.title} ({self.get_gender_display()})"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.brand.name}-{self.title}")
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        self.is_in_stock = self.stock_quantity > 0
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("products:product_detail", kwargs={"slug": self.slug})

    @property
    def effective_price(self):
        if self.discount_price and self.discount_price > 0 and self.discount_price < self.price:
            return self.discount_price
        return self.price

    @property
    def has_discount(self):
        return bool(self.discount_price and self.discount_price > 0 and self.discount_price < self.price)

    @property
    def discount_percentage(self):
        if self.has_discount:
            savings = self.price - self.discount_price
            return int(round((savings / self.price) * Decimal(100)))
        return 0

    @property
    def primary_image_url(self):
        primary = self.images.filter(is_primary=True).first()
        if not primary:
            primary = self.images.first()
        if primary:
            if primary.image:
                return primary.image.url
            if primary.image_url:
                return primary.image_url
        return None

    @property
    def average_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            avg = sum(r.rating for r in reviews) / len(reviews)
            return round(avg, 1)
        return 5.0  # default rating for new arrivals

    @property
    def total_reviews(self):
        return self.reviews.count()


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/gallery/", blank=True, null=True)
    image_url = models.URLField(blank=True, null=True, max_length=500, help_text="Direct high-res photo URL")
    alt_text = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return f"Image for {self.product.title}"

    @property
    def url(self):
        if self.image:
            return self.image.url
        if self.image_url:
            return self.image_url
        return ""


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    rating = models.PositiveSmallIntegerField(
        choices=[(1, "1 Star"), (2, "2 Stars"), (3, "3 Stars"), (4, "4 Stars"), (5, "5 Stars")],
        default=5,
    )
    headline = models.CharField(max_length=150)
    comment = models.TextField()
    is_verified_purchase = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} - {self.rating}★ on {self.product.title}"


class Banner(models.Model):
    title = models.CharField(max_length=150)
    subtitle = models.CharField(max_length=255, blank=True)
    image_url = models.URLField(max_length=500, blank=True)
    link_url = models.CharField(max_length=255, default="/watches/")
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]

    def __str__(self):
        return self.title
