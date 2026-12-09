from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager


class CustomUserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required.")

        email = self.normalize_email(email).strip().lower()
        extra_fields.setdefault("role", "USER")
        user = self.model(email=email, **extra_fields)

        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()

        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        if not password:
            raise ValueError("A password is required for a superuser.")

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("role", "ADMIN")

        if extra_fields.get("is_staff") is not True:
            raise ValueError("A superuser must have is_staff=True.")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("A superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


# Custom User Model
class CustomUser(AbstractUser):
    username = None

    ROLE_CHOICES = [
        ("ADMIN", "Admin"),
        ("USER", "User"),
    ]

    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, blank=True)

    profile_image = models.ImageField(
        upload_to="profile_images/",
        blank=True,
        null=True,
    )

    marketing_consent = models.BooleanField(default=False)

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default="USER",
    )

    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = CustomUserManager()

    def __str__(self):
        return self.email

    @property
    def is_admin_role(self):
        return self.role == "ADMIN" or self.is_superuser or self.is_staff


# =====================================================
# TABLE 1: ADMIN SIDEBAR MENU
# =====================================================
class AdminSidebarMenu(models.Model):
    name = models.CharField(max_length=100)
    sort_order = models.PositiveIntegerField(default=0)
    is_visible = models.BooleanField(default=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="submenus",
    )

    class Meta:
        db_table = "admin_sidebar_menu"
        ordering = ("sort_order", "id")
        verbose_name = "Sidebar Menu"
        verbose_name_plural = "Sidebar Menus"

    def __str__(self):
        return self.name

    @property
    def url(self):
        url_map = {
            "Dashboard": "/admin-panel/",
            "Products": "/admin-panel/products/",
            "Watch Categories": "/admin-panel/categories/",
            "Cart": "/admin-panel/carts/",
            "Orders": "/admin-panel/orders/",
            "Customers / Accounts": "/admin-panel/users/",
            "Payments": "/admin-panel/payments/",
            "Inventory": "/admin-panel/inventory/",
            "Reviews & Ratings": "/admin-panel/reviews/",
            "Banners": "/admin-panel/banners/",
            "Coupons & Offers": "/admin-panel/coupons/",
            "Reports": "/admin-panel/reports/",
            "Settings": "/admin-panel/settings/",
            # Existing aliases
            "Watches & Catalog": "/admin-panel/products/",
            "All Watches": "/admin-panel/products/",
            "Add New Watch": "/admin-panel/products/add/",
            "Categories": "/admin-panel/categories/",
            "Brands": "/admin-panel/categories/",
            "Orders Management": "/admin-panel/orders/",
            "All Orders": "/admin-panel/orders/",
            "Pending Orders": "/admin-panel/orders/?status=PENDING",
            "Delivered Orders": "/admin-panel/orders/?status=DELIVERED",
            "Customer Management": "/admin-panel/users/",
            "All Customers": "/admin-panel/users/",
            "Customer Reviews": "/admin-panel/reviews/",
            "Product Reviews": "/admin-panel/reviews/",
            "Menu & Permissions": "/admin-panel/permissions/",
            "Sidebar Menus": "/admin-panel/permissions/",
            "Role Permissions": "/admin-panel/permissions/",
            "Storefront": "/",
            # User panel items
            "My Account": "/dashboard/",
            "My Orders": "/dashboard/#orders",
            "Shopping Bag": "/cart/",
        }
        return url_map.get(self.name, "/admin-panel/")

    @property
    def icon(self):
        icon_map = {
            "Dashboard": "dashboard",
            "Products": "products",
            "Watch Categories": "watch",
            "Cart": "shopping-cart",
            "Orders": "shopping-bag",
            "Customers / Accounts": "users",
            "Payments": "credit-card",
            "Inventory": "inventory",
            "Reviews & Ratings": "star",
            "Banners": "image",
            "Coupons & Offers": "tag",
            "Reports": "bar-chart",
            "Settings": "settings",
            # Existing aliases
            "Watches & Catalog": "watch",
            "All Watches": "watch",
            "Add New Watch": "plus-circle",
            "Categories": "tag",
            "Brands": "award",
            "Orders Management": "shopping-bag",
            "All Orders": "shopping-bag",
            "Pending Orders": "clock",
            "Delivered Orders": "check-circle",
            "Customer Management": "users",
            "All Customers": "users",
            "Customer Reviews": "star",
            "Product Reviews": "star",
            "Menu & Permissions": "shield-check",
            "Sidebar Menus": "menu",
            "Role Permissions": "key",
            "Storefront": "external-link",
            "My Account": "user",
            "My Orders": "package",
            "Shopping Bag": "shopping-cart",
        }
        return icon_map.get(self.name, "folder")


# =====================================================
# TABLE 2: ADMIN MENU PERMISSION
# =====================================================
class AdminMenuPermission(models.Model):
    ROLE_CHOICES = [
        ("ADMIN", "Admin"),
        ("USER", "User"),
    ]

    menu = models.ForeignKey(
        AdminSidebarMenu,
        on_delete=models.CASCADE,
        related_name="permissions",
    )
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
    )
    can_view = models.BooleanField(default=False)
    can_add = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)
    can_export = models.BooleanField(default=False)

    class Meta:
        db_table = "admin_menu_permission"
        ordering = ("menu", "role")
        constraints = [
            models.UniqueConstraint(
                fields=("menu", "role"),
                name="unique_menu_role_permission",
            )
        ]
        verbose_name = "Menu Permission"
        verbose_name_plural = "Menu Permissions"

    def __str__(self):
        return f"{self.menu.name} - {self.role}"
