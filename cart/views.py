import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
from products.models import Product
from .services import CartService


def cart_detail_view(request):
    cart = CartService.get_cart(request)
    subtotal = cart.subtotal if cart else 0
    shipping_fee = 0 if subtotal >= 10000 else (500 if subtotal > 0 else 0)
    grand_total = subtotal + shipping_fee

    context = {
        "cart": cart,
        "items": cart.items.select_related("product__brand").all() if cart else [],
        "subtotal": subtotal,
        "shipping_fee": shipping_fee,
        "grand_total": grand_total,
        "free_shipping_threshold": 10000,
    }
    return render(request, "cart/cart_detail.html", context)


@require_POST
def add_to_cart_view(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = CartService.get_cart(request)

    # Check if quantity came from JSON or POST form
    quantity = 1
    if request.content_type == "application/json":
        try:
            body = json.loads(request.body)
            quantity = int(body.get("quantity", 1))
        except (ValueError, TypeError):
            quantity = 1
    else:
        quantity = int(request.POST.get("quantity", 1))

    success, message = CartService.add_item(cart, product, quantity=quantity)

    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest" or request.content_type == "application/json"

    if is_ajax:
        return JsonResponse({
            "success": success,
            "message": message,
            "cart_total_items": cart.total_items,
            "cart_subtotal": float(cart.subtotal),
        })

    if success:
        messages.success(request, message)
    else:
        messages.error(request, message)

    return redirect(request.META.get("HTTP_REFERER", "cart:cart_detail"))


@require_POST
def update_cart_view(request, product_id):
    cart = CartService.get_cart(request)
    
    quantity = 1
    if request.content_type == "application/json":
        try:
            body = json.loads(request.body)
            quantity = int(body.get("quantity", 1))
        except (ValueError, TypeError):
            quantity = 1
    else:
        quantity = int(request.POST.get("quantity", 1))

    success, message = CartService.update_item(cart, product_id, quantity)

    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest" or request.content_type == "application/json"

    if is_ajax:
        return JsonResponse({
            "success": success,
            "message": message,
            "cart_total_items": cart.total_items,
            "cart_subtotal": float(cart.subtotal),
        })

    if success:
        messages.success(request, message)
    else:
        messages.error(request, message)

    return redirect("cart:cart_detail")


@require_POST
def remove_from_cart_view(request, product_id):
    cart = CartService.get_cart(request)
    CartService.remove_item(cart, product_id)

    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"

    if is_ajax:
        return JsonResponse({
            "success": True,
            "message": "Item removed from cart.",
            "cart_total_items": cart.total_items,
            "cart_subtotal": float(cart.subtotal),
        })

    messages.info(request, "Item removed from your bag.")
    return redirect("cart:cart_detail")


@require_POST
def clear_cart_view(request):
    cart = CartService.get_cart(request)
    CartService.clear_cart(cart)
    messages.info(request, "Your shopping bag has been cleared.")
    return redirect("cart:cart_detail")
