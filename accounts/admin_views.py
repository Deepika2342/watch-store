import csv
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.conf import settings as django_settings
from django.db.models import Sum, Count, Q, F
from django.http import HttpResponse
from decimal import Decimal

from .models import CustomUser, AdminSidebarMenu, AdminMenuPermission
from .sidebar_service import get_dynamic_sidebar
from products.models import Product, Brand, Category, ProductImage, Review, Banner
from orders.models import Order, OrderItem, Coupon
from cart.models import Cart


def is_admin(user):
    return user.is_authenticated and (
        getattr(user, "role", "") == "ADMIN" or user.is_staff or user.is_superuser
    )


def admin_required(view_func):
    return login_required(user_passes_test(is_admin, login_url="account_login")(view_func))


@admin_required
def admin_dashboard_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    # Metrics
    total_sales = Order.objects.aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    total_users = CustomUser.objects.count()

    pending_orders_count = Order.objects.filter(status="PENDING").count()
    processing_orders_count = Order.objects.filter(status="PROCESSING").count()

    recent_orders = Order.objects.select_related("user").prefetch_related("items").order_by("-created_at")[:8]
    low_stock_watches = Product.objects.filter(stock_quantity__lte=5, is_active=True).select_related("brand")[:6]

    context = {
        "sidebar": sidebar,
        "active_menu": "Dashboard",
        "total_sales": total_sales,
        "total_orders": total_orders,
        "total_products": total_products,
        "total_users": total_users,
        "pending_orders_count": pending_orders_count,
        "processing_orders_count": processing_orders_count,
        "recent_orders": recent_orders,
        "low_stock_watches": low_stock_watches,
    }
    return render(request, "admin_panel/dashboard.html", context)


@admin_required
def admin_products_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    queryset = Product.objects.select_related("brand", "category").prefetch_related("images").order_by("-created_at")

    q = request.GET.get("q", "").strip()
    if q:
        queryset = queryset.filter(
            Q(title__icontains=q) | Q(sku__icontains=q) | Q(brand__name__icontains=q)
        )

    gender = request.GET.get("gender")
    if gender:
        queryset = queryset.filter(gender=gender)

    stock_filter = request.GET.get("stock")
    if stock_filter == "low":
        queryset = queryset.filter(stock_quantity__lte=5)
    elif stock_filter == "out":
        queryset = queryset.filter(stock_quantity=0)

    context = {
        "sidebar": sidebar,
        "active_menu": "Products",
        "products": queryset,
        "search_query": q,
        "selected_gender": gender or "",
        "selected_stock": stock_filter or "",
    }
    return render(request, "admin_panel/products_list.html", context)


@admin_required
def admin_add_product_view(request):
    sidebar = get_dynamic_sidebar(request.user)
    brands = Brand.objects.all()
    categories = Category.objects.all()

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        sku = request.POST.get("sku", "").strip()
        brand_id = request.POST.get("brand_id")
        category_id = request.POST.get("category_id")
        gender = request.POST.get("gender", "MEN")
        price = request.POST.get("price")
        discount_price = request.POST.get("discount_price") or None
        stock = request.POST.get("stock_quantity", 10)
        movement = request.POST.get("movement_type", "AUTOMATIC")
        case_material = request.POST.get("case_material", "316L Stainless Steel")
        case_diameter = request.POST.get("case_diameter_mm", 40.0)
        dial_color = request.POST.get("dial_color", "Black")
        strap_material = request.POST.get("strap_material", "Leather")
        water_resistance = request.POST.get("water_resistance_atm", 5)
        glass = request.POST.get("glass_material", "Sapphire Crystal")
        short_desc = request.POST.get("short_description", "").strip()
        desc = request.POST.get("description", "").strip()
        image_url = request.POST.get("image_url", "").strip()
        is_featured = request.POST.get("is_featured") == "1"
        is_new_arrival = request.POST.get("is_new_arrival") == "1"

        if title and sku and price and brand_id:
            brand = get_object_or_404(Brand, pk=brand_id)
            category = Category.objects.filter(pk=category_id).first() if category_id else None

            product = Product.objects.create(
                title=title,
                sku=sku,
                brand=brand,
                category=category,
                gender=gender,
                price=Decimal(price),
                discount_price=Decimal(discount_price) if discount_price else None,
                stock_quantity=int(stock),
                movement_type=movement,
                case_material=case_material,
                case_diameter_mm=Decimal(case_diameter),
                dial_color=dial_color,
                strap_material=strap_material,
                water_resistance_atm=int(water_resistance),
                glass_material=glass,
                short_description=short_desc,
                description=desc,
                is_featured=is_featured,
                is_new_arrival=is_new_arrival,
            )

            if image_url:
                ProductImage.objects.create(
                    product=product,
                    image_url=image_url,
                    is_primary=True,
                )

            messages.success(request, f"Watch '{product.title}' created successfully!")
            return redirect("admin_products")
        else:
            messages.error(request, "Please fill in all required fields (Title, SKU, Brand, Price).")

    context = {
        "sidebar": sidebar,
        "active_menu": "Products",
        "brands": brands,
        "categories": categories,
        "movement_choices": Product.MOVEMENT_CHOICES,
        "gender_choices": Product.GENDER_CHOICES,
    }
    return render(request, "admin_panel/product_form.html", context)


@admin_required
def admin_edit_product_view(request, product_id):
    sidebar = get_dynamic_sidebar(request.user)
    product = get_object_or_404(Product, pk=product_id)
    brands = Brand.objects.all()
    categories = Category.objects.all()

    if request.method == "POST":
        product.title = request.POST.get("title", product.title).strip()
        product.sku = request.POST.get("sku", product.sku).strip()
        brand_id = request.POST.get("brand_id")
        if brand_id:
            product.brand = get_object_or_404(Brand, pk=brand_id)
        category_id = request.POST.get("category_id")
        product.category = Category.objects.filter(pk=category_id).first() if category_id else None
        product.gender = request.POST.get("gender", product.gender)
        product.price = Decimal(request.POST.get("price", product.price))
        disc = request.POST.get("discount_price")
        product.discount_price = Decimal(disc) if disc else None
        product.stock_quantity = int(request.POST.get("stock_quantity", product.stock_quantity))
        product.movement_type = request.POST.get("movement_type", product.movement_type)
        product.case_material = request.POST.get("case_material", product.case_material)
        product.case_diameter_mm = Decimal(request.POST.get("case_diameter_mm", product.case_diameter_mm))
        product.dial_color = request.POST.get("dial_color", product.dial_color)
        product.strap_material = request.POST.get("strap_material", product.strap_material)
        product.water_resistance_atm = int(request.POST.get("water_resistance_atm", product.water_resistance_atm))
        product.glass_material = request.POST.get("glass_material", product.glass_material)
        product.short_description = request.POST.get("short_description", product.short_description).strip()
        product.description = request.POST.get("description", product.description).strip()
        product.is_featured = request.POST.get("is_featured") == "1"
        product.is_new_arrival = request.POST.get("is_new_arrival") == "1"
        product.is_active = request.POST.get("is_active") == "1"

        product.save()

        image_url = request.POST.get("image_url", "").strip()
        if image_url:
            primary_img = product.images.filter(is_primary=True).first()
            if primary_img:
                primary_img.image_url = image_url
                primary_img.save()
            else:
                ProductImage.objects.create(product=product, image_url=image_url, is_primary=True)

        messages.success(request, f"Watch '{product.title}' updated successfully!")
        return redirect("admin_products")

    context = {
        "sidebar": sidebar,
        "active_menu": "Products",
        "product": product,
        "brands": brands,
        "categories": categories,
        "movement_choices": Product.MOVEMENT_CHOICES,
        "gender_choices": Product.GENDER_CHOICES,
    }
    return render(request, "admin_panel/product_form.html", context)


@admin_required
def admin_delete_product_view(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    title = product.title
    product.delete()
    messages.success(request, f"Watch '{title}' deleted.")
    return redirect("admin_products")


@admin_required
def admin_orders_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    queryset = Order.objects.prefetch_related("items__product").order_by("-created_at")

    status_filter = request.GET.get("status")
    if status_filter:
        queryset = queryset.filter(status=status_filter)

    q = request.GET.get("q", "").strip()
    if q:
        queryset = queryset.filter(
            Q(order_number__icontains=q)
            | Q(customer_name__icontains=q)
            | Q(customer_email__icontains=q)
            | Q(customer_phone__icontains=q)
        )

    context = {
        "sidebar": sidebar,
        "active_menu": "Orders",
        "orders": queryset,
        "selected_status": status_filter or "",
        "search_query": q,
        "status_choices": Order.STATUS_CHOICES,
    }
    return render(request, "admin_panel/orders_list.html", context)


@admin_required
def admin_update_order_status_view(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    if request.method == "POST":
        new_status = request.POST.get("status")
        tracking_number = request.POST.get("tracking_number", "").strip()
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            if tracking_number:
                order.tracking_number = tracking_number
            order.save()
            messages.success(request, f"Order #{order.order_number} status updated to {order.get_status_display()}!")
    return redirect(request.META.get("HTTP_REFERER", "admin_orders"))


@admin_required
def admin_users_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    users = CustomUser.objects.all().order_by("-date_joined")
    q = request.GET.get("q", "").strip()
    if q:
        users = users.filter(
            Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )

    role_filter = request.GET.get("role")
    if role_filter:
        users = users.filter(role=role_filter)

    context = {
        "sidebar": sidebar,
        "active_menu": "Customers / Accounts",
        "users": users,
        "selected_role": role_filter or "",
        "search_query": q,
    }
    return render(request, "admin_panel/users_list.html", context)


@admin_required
def admin_toggle_user_role_view(request, user_id):
    user = get_object_or_404(CustomUser, pk=user_id)
    if user == request.user:
        messages.error(request, "You cannot modify your own administrator role.")
        return redirect("admin_users")

    if request.method == "POST":
        new_role = request.POST.get("role")
        if new_role in ["ADMIN", "USER"]:
            user.role = new_role
            if new_role == "ADMIN":
                user.is_staff = True
            else:
                user.is_staff = False
            user.save()
            messages.success(request, f"User {user.email} role updated to {user.role}!")

    return redirect("admin_users")


@admin_required
def admin_categories_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    if request.method == "POST":
        cat_name = request.POST.get("category_name", "").strip()
        gender = request.POST.get("gender_target", "UNISEX")
        if cat_name:
            Category.objects.get_or_create(
                name=cat_name,
                defaults={"gender_target": gender},
            )
            messages.success(request, f"Category '{cat_name}' added successfully!")
            return redirect("admin_categories")

    categories = Category.objects.all().order_by("name")
    brands = Brand.objects.all().order_by("name")

    context = {
        "sidebar": sidebar,
        "active_menu": "Watch Categories",
        "categories": categories,
        "brands": brands,
    }
    return render(request, "admin_panel/categories_list.html", context)


@admin_required
def admin_reviews_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    reviews = Review.objects.select_related("product", "user").order_by("-created_at")

    if request.method == "POST":
        review_id = request.POST.get("delete_review_id")
        if review_id:
            Review.objects.filter(pk=review_id).delete()
            messages.success(request, "Review removed.")
            return redirect("admin_reviews")

    context = {
        "sidebar": sidebar,
        "active_menu": "Reviews & Ratings",
        "reviews": reviews,
    }
    return render(request, "admin_panel/reviews_list.html", context)


@admin_required
def admin_permissions_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    # Handle update permissions POST
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "save_permissions":
            # Loop over all existing permissions
            for perm in AdminMenuPermission.objects.select_related("menu").all():
                key_prefix = f"perm_{perm.id}"
                perm.can_view = request.POST.get(f"{key_prefix}_view") == "1"
                perm.can_add = request.POST.get(f"{key_prefix}_add") == "1"
                perm.can_edit = request.POST.get(f"{key_prefix}_edit") == "1"
                perm.can_delete = request.POST.get(f"{key_prefix}_delete") == "1"
                perm.can_export = request.POST.get(f"{key_prefix}_export") == "1"
                perm.save()

            messages.success(request, "Role permissions updated successfully! Dynamic sidebar refreshed.")
            return redirect("admin_permissions")

        elif action == "add_menu":
            menu_name = request.POST.get("menu_name", "").strip()
            parent_id = request.POST.get("parent_id")
            sort_order = int(request.POST.get("sort_order", 0))

            if menu_name:
                parent = AdminSidebarMenu.objects.filter(pk=parent_id).first() if parent_id else None
                menu = AdminSidebarMenu.objects.create(
                    name=menu_name,
                    parent=parent,
                    sort_order=sort_order,
                    is_visible=True,
                )
                # Create initial permissions for ADMIN and USER
                AdminMenuPermission.objects.create(
                    menu=menu,
                    role="ADMIN",
                    can_view=True,
                    can_add=True,
                    can_edit=True,
                    can_delete=True,
                    can_export=True,
                )
                AdminMenuPermission.objects.create(
                    menu=menu,
                    role="USER",
                    can_view=False,
                    can_add=False,
                    can_edit=False,
                    can_delete=False,
                    can_export=False,
                )
                messages.success(request, f"New menu item '{menu_name}' created!")
                return redirect("admin_permissions")

    # Fetch all menus and permissions
    menus = AdminSidebarMenu.objects.select_related("parent").prefetch_related("permissions").order_by("parent_id", "sort_order", "id")
    parent_menus = AdminSidebarMenu.objects.filter(parent__isnull=True).order_by("sort_order")

    context = {
        "sidebar": sidebar,
        "active_menu": "Settings",
        "menus": menus,
        "parent_menus": parent_menus,
    }
    return render(request, "admin_panel/permissions_list.html", context)


@admin_required
def admin_carts_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    if request.method == "POST":
        delete_cart_id = request.POST.get("delete_cart_id")
        if delete_cart_id:
            Cart.objects.filter(pk=delete_cart_id).delete()
            messages.success(request, "Cart cleared successfully.")
            return redirect("admin_carts")

    carts = (
        Cart.objects.select_related("user")
        .prefetch_related("items__product__brand")
        .order_by("-updated_at")
    )
    active_carts = [c for c in carts if not c.is_empty]
    total_cart_value = sum((c.subtotal for c in active_carts), Decimal("0.00"))
    total_cart_items = sum((c.total_items for c in active_carts), 0)

    context = {
        "sidebar": sidebar,
        "active_menu": "Cart",
        "carts": active_carts,
        "total_cart_value": total_cart_value,
        "total_cart_items": total_cart_items,
    }
    return render(request, "admin_panel/carts_list.html", context)


@admin_required
def admin_payments_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    if request.method == "POST":
        order_id = request.POST.get("order_id")
        new_payment_status = request.POST.get("payment_status")
        if order_id and new_payment_status in dict(Order.PAYMENT_STATUS_CHOICES):
            order = get_object_or_404(Order, pk=order_id)
            order.payment_status = new_payment_status
            order.save(update_fields=["payment_status", "updated_at"])
            messages.success(
                request,
                f"Payment status for Order #{order.order_number} updated to {order.get_payment_status_display()}.",
            )
            return redirect("admin_payments")

    queryset = Order.objects.select_related("user").order_by("-created_at")

    payment_status = request.GET.get("payment_status", "").strip()
    if payment_status:
        queryset = queryset.filter(payment_status=payment_status)

    payment_method = request.GET.get("payment_method", "").strip()
    if payment_method:
        queryset = queryset.filter(payment_method=payment_method)

    q = request.GET.get("q", "").strip()
    if q:
        queryset = queryset.filter(
            Q(order_number__icontains=q)
            | Q(customer_name__icontains=q)
            | Q(customer_email__icontains=q)
        )

    paid_total = Order.objects.filter(payment_status="PAID").aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
    pending_total = Order.objects.filter(payment_status="PENDING").aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
    failed_count = Order.objects.filter(payment_status="FAILED").count()

    context = {
        "sidebar": sidebar,
        "active_menu": "Payments",
        "orders": queryset,
        "selected_payment_status": payment_status,
        "selected_payment_method": payment_method,
        "search_query": q,
        "payment_status_choices": Order.PAYMENT_STATUS_CHOICES,
        "payment_method_choices": Order.PAYMENT_METHOD_CHOICES,
        "paid_total": paid_total,
        "pending_total": pending_total,
        "failed_count": failed_count,
    }
    return render(request, "admin_panel/payments_list.html", context)


@admin_required
def admin_inventory_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    if request.method == "POST":
        product_id = request.POST.get("product_id")
        stock_qty = request.POST.get("stock_quantity")
        if product_id and stock_qty is not None:
            product = get_object_or_404(Product, pk=product_id)
            try:
                qty = max(0, int(stock_qty))
                product.stock_quantity = qty
                product.save()
                messages.success(request, f"Stock for '{product.title}' updated to {qty} units.")
            except ValueError:
                messages.error(request, "Please enter a valid stock quantity.")
            return redirect("admin_inventory")

    queryset = Product.objects.select_related("brand", "category").order_by("stock_quantity", "title")

    stock_filter = request.GET.get("stock", "").strip()
    if stock_filter == "low":
        queryset = queryset.filter(stock_quantity__gt=0, stock_quantity__lte=5)
    elif stock_filter == "out":
        queryset = queryset.filter(stock_quantity=0)
    elif stock_filter == "healthy":
        queryset = queryset.filter(stock_quantity__gt=5)

    q = request.GET.get("q", "").strip()
    if q:
        queryset = queryset.filter(
            Q(title__icontains=q) | Q(sku__icontains=q) | Q(brand__name__icontains=q)
        )

    out_of_stock_count = Product.objects.filter(stock_quantity=0).count()
    low_stock_count = Product.objects.filter(stock_quantity__gt=0, stock_quantity__lte=5).count()
    total_units = Product.objects.aggregate(total=Sum("stock_quantity"))["total"] or 0

    context = {
        "sidebar": sidebar,
        "active_menu": "Inventory",
        "products": queryset,
        "selected_stock": stock_filter,
        "search_query": q,
        "out_of_stock_count": out_of_stock_count,
        "low_stock_count": low_stock_count,
        "total_units": total_units,
    }
    return render(request, "admin_panel/inventory_list.html", context)


@admin_required
def admin_banners_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_banner":
            title = request.POST.get("title", "").strip()
            subtitle = request.POST.get("subtitle", "").strip()
            image_url = request.POST.get("image_url", "").strip()
            link_url = request.POST.get("link_url", "/watches/").strip() or "/watches/"
            sort_order = int(request.POST.get("sort_order") or 0)
            if title:
                Banner.objects.create(
                    title=title,
                    subtitle=subtitle,
                    image_url=image_url,
                    link_url=link_url,
                    sort_order=sort_order,
                    is_active=True,
                )
                messages.success(request, f"Banner '{title}' added successfully.")
            return redirect("admin_banners")

        elif action == "toggle_banner":
            banner = get_object_or_404(Banner, pk=request.POST.get("banner_id"))
            banner.is_active = not banner.is_active
            banner.save(update_fields=["is_active"])
            messages.success(request, f"Banner '{banner.title}' status updated.")
            return redirect("admin_banners")

        elif action == "delete_banner":
            banner = get_object_or_404(Banner, pk=request.POST.get("banner_id"))
            title = banner.title
            banner.delete()
            messages.success(request, f"Banner '{title}' deleted.")
            return redirect("admin_banners")

    banners = Banner.objects.all()
    context = {
        "sidebar": sidebar,
        "active_menu": "Banners",
        "banners": banners,
    }
    return render(request, "admin_panel/banners_list.html", context)


@admin_required
def admin_coupons_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_coupon":
            code = request.POST.get("code", "").strip().upper()
            description = request.POST.get("description", "").strip()
            discount_percent = int(request.POST.get("discount_percent") or 10)
            min_order_amount = request.POST.get("min_order_amount") or "0.00"
            valid_until = request.POST.get("valid_until") or None
            if code:
                Coupon.objects.get_or_create(
                    code=code,
                    defaults={
                        "description": description,
                        "discount_percent": min(max(discount_percent, 1), 90),
                        "min_order_amount": Decimal(min_order_amount),
                        "valid_until": valid_until,
                        "is_active": True,
                    },
                )
                messages.success(request, f"Coupon '{code}' saved successfully.")
            return redirect("admin_coupons")

        elif action == "toggle_coupon":
            coupon = get_object_or_404(Coupon, pk=request.POST.get("coupon_id"))
            coupon.is_active = not coupon.is_active
            coupon.save(update_fields=["is_active"])
            messages.success(request, f"Coupon '{coupon.code}' status updated.")
            return redirect("admin_coupons")

        elif action == "delete_coupon":
            coupon = get_object_or_404(Coupon, pk=request.POST.get("coupon_id"))
            code = coupon.code
            coupon.delete()
            messages.success(request, f"Coupon '{code}' deleted.")
            return redirect("admin_coupons")

    coupons = Coupon.objects.all()
    discounted_products = Product.objects.filter(discount_price__isnull=False).select_related("brand")
    context = {
        "sidebar": sidebar,
        "active_menu": "Coupons & Offers",
        "coupons": coupons,
        "discounted_products": discounted_products,
    }
    return render(request, "admin_panel/coupons_list.html", context)


@admin_required
def admin_reports_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    if request.GET.get("export") == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="watch_store_orders_report.csv"'
        writer = csv.writer(response)
        writer.writerow(["Order Number", "Customer", "Email", "Total Amount", "Payment Method", "Payment Status", "Order Status", "Date"])
        for o in Order.objects.order_by("-created_at"):
            writer.writerow([
                o.order_number,
                o.customer_name,
                o.customer_email,
                o.total_amount,
                o.payment_method,
                o.payment_status,
                o.status,
                o.created_at.strftime("%Y-%m-%d %H:%M"),
            ])
        return response

    total_revenue = Order.objects.aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
    paid_revenue = Order.objects.filter(payment_status="PAID").aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
    total_orders = Order.objects.count()
    delivered_orders = Order.objects.filter(status="DELIVERED").count()
    status_breakdown = (
        Order.objects.values("status")
        .annotate(count=Count("id"), revenue=Sum("total_amount"))
        .order_by("-count")
    )
    payment_breakdown = (
        Order.objects.values("payment_method")
        .annotate(count=Count("id"), revenue=Sum("total_amount"))
        .order_by("-revenue")
    )
    top_products = (
        OrderItem.objects.values("product_title_snapshot", "product_sku_snapshot")
        .annotate(units_sold=Sum("quantity"), revenue=Sum("line_total"))
        .order_by("-units_sold")[:8]
    )
    inventory_value = (
        Product.objects.filter(is_active=True).aggregate(
            total=Sum(F("price") * F("stock_quantity"))
        )["total"]
        or Decimal("0.00")
    )

    context = {
        "sidebar": sidebar,
        "active_menu": "Reports",
        "total_revenue": total_revenue,
        "paid_revenue": paid_revenue,
        "total_orders": total_orders,
        "delivered_orders": delivered_orders,
        "status_breakdown": status_breakdown,
        "payment_breakdown": payment_breakdown,
        "top_products": top_products,
        "inventory_value": inventory_value,
    }
    return render(request, "admin_panel/reports.html", context)


@admin_required
def admin_settings_view(request):
    sidebar = get_dynamic_sidebar(request.user)

    if request.method == "POST":
        menu_id = request.POST.get("toggle_menu_id")
        if menu_id:
            menu = get_object_or_404(AdminSidebarMenu, pk=menu_id)
            menu.is_visible = not menu.is_visible
            menu.save(update_fields=["is_visible"])
            messages.success(request, f"Visibility updated for menu '{menu.name}'.")
            return redirect("admin_settings")

    menus = AdminSidebarMenu.objects.filter(parent__isnull=True).order_by("sort_order", "id")
    admin_count = CustomUser.objects.filter(Q(role="ADMIN") | Q(is_staff=True) | Q(is_superuser=True)).count()

    context = {
        "sidebar": sidebar,
        "active_menu": "Settings",
        "menus": menus,
        "admin_count": admin_count,
        "email_verification": getattr(django_settings, "ACCOUNT_EMAIL_VERIFICATION", "mandatory"),
        "otp_login_enabled": getattr(django_settings, "ACCOUNT_LOGIN_BY_CODE_ENABLED", True),
        "debug_mode": getattr(django_settings, "DEBUG", False),
    }
    return render(request, "admin_panel/settings.html", context)
