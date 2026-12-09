from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Category, Brand, Product, Review


def home_view(request):
    featured_watches = Product.objects.filter(is_active=True, is_featured=True).select_related("brand")[:6]
    men_highlights = Product.objects.filter(is_active=True, gender="MEN").select_related("brand")[:4]
    women_highlights = Product.objects.filter(is_active=True, gender="WOMEN").select_related("brand")[:4]
    new_arrivals = Product.objects.filter(is_active=True, is_new_arrival=True).select_related("brand")[:4]
    brands = Brand.objects.filter(is_featured=True)

    context = {
        "featured_watches": featured_watches,
        "men_highlights": men_highlights,
        "women_highlights": women_highlights,
        "new_arrivals": new_arrivals,
        "brands": brands,
    }
    return render(request, "products/home.html", context)


def product_list_view(request, gender_filter=None):
    queryset = Product.objects.filter(is_active=True).select_related("brand", "category")

    # Gender filter from URL route (e.g. /watches/men/ or /watches/women/)
    active_gender = gender_filter or request.GET.get("gender")
    if active_gender and active_gender.upper() in ["MEN", "WOMEN", "UNISEX"]:
        active_gender = active_gender.upper()
        queryset = queryset.filter(Q(gender=active_gender) | Q(gender="UNISEX"))

    # Search keyword
    query = request.GET.get("q", "").strip()
    if query:
        queryset = queryset.filter(
            Q(title__icontains=query)
            | Q(brand__name__icontains=query)
            | Q(description__icontains=query)
            | Q(sku__icontains=query)
            | Q(movement_type__icontains=query)
        )

    # Brand filter
    brand_slug = request.GET.get("brand")
    if brand_slug:
        queryset = queryset.filter(brand__slug=brand_slug)

    # Movement filter
    movement = request.GET.get("movement")
    if movement:
        queryset = queryset.filter(movement_type=movement)

    # Price range
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")
    if min_price:
        try:
            queryset = queryset.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            queryset = queryset.filter(price__lte=float(max_price))
        except ValueError:
            pass

    # In-stock only filter
    in_stock_only = request.GET.get("in_stock") == "1"
    if in_stock_only:
        queryset = queryset.filter(stock_quantity__gt=0)

    # Sorting
    sort = request.GET.get("sort", "featured")
    if sort == "price_low":
        queryset = queryset.order_by("price")
    elif sort == "price_high":
        queryset = queryset.order_by("-price")
    elif sort == "newest":
        queryset = queryset.order_by("-created_at")
    elif sort == "name":
        queryset = queryset.order_by("title")
    else:
        queryset = queryset.order_by("-is_featured", "-created_at")

    all_brands = Brand.objects.all()
    all_categories = Category.objects.filter(is_active=True)

    page_title = "All Luxury Watches"
    if active_gender == "MEN":
        page_title = "Men's Luxury Watches"
    elif active_gender == "WOMEN":
        page_title = "Women's Luxury Watches"

    context = {
        "products": queryset,
        "total_count": queryset.count(),
        "active_gender": active_gender,
        "selected_brand": brand_slug,
        "selected_movement": movement,
        "min_price": min_price or "",
        "max_price": max_price or "",
        "in_stock_only": in_stock_only,
        "current_sort": sort,
        "search_query": query,
        "brands": all_brands,
        "categories": all_categories,
        "movement_choices": Product.MOVEMENT_CHOICES,
        "page_title": page_title,
    }
    return render(request, "products/product_list.html", context)


def product_detail_view(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("brand", "category").prefetch_related("images", "reviews__user"),
        slug=slug,
        is_active=True,
    )

    related_watches = (
        Product.objects.filter(is_active=True, gender=product.gender)
        .exclude(pk=product.pk)
        .select_related("brand")[:4]
    )

    # Review submission
    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.warning(request, "Please sign in to leave a verified review.")
            return redirect(f"/accounts/login/?next={request.path}")

        rating = request.POST.get("rating", 5)
        headline = request.POST.get("headline", "").strip()
        comment = request.POST.get("comment", "").strip()

        if headline and comment:
            Review.objects.create(
                product=product,
                user=request.user,
                rating=int(rating),
                headline=headline,
                comment=comment,
                is_verified_purchase=True,
            )
            messages.success(request, "Thank you! Your review has been published.")
            return redirect("products:product_detail", slug=slug)
        else:
            messages.error(request, "Please provide both a review headline and comment.")

    context = {
        "product": product,
        "related_watches": related_watches,
        "reviews": product.reviews.all(),
    }
    return render(request, "products/product_detail.html", context)
