from django.shortcuts import render, get_object_or_404, redirect
from django.db import transaction
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from decimal import Decimal
from cart.services import CartService
from .models import Order, OrderItem, Address


def checkout_view(request):
    cart = CartService.get_cart(request)
    if not cart or cart.is_empty:
        messages.warning(request, "Your bag is empty. Please add a watch before checking out.")
        return redirect("products:product_list")

    subtotal = cart.subtotal
    shipping_fee = Decimal("0.00") if subtotal >= Decimal("10000.00") else Decimal("500.00")
    total_amount = subtotal + shipping_fee

    saved_addresses = []
    if request.user.is_authenticated:
        saved_addresses = Address.objects.filter(user=request.user)

    if request.method == "POST":
        # Check if user picked an existing saved address
        saved_address_id = request.POST.get("saved_address_id")
        
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        street = request.POST.get("street_address", "").strip()
        apartment = request.POST.get("apartment", "").strip()
        city = request.POST.get("city", "").strip()
        state = request.POST.get("state", "").strip()
        postal_code = request.POST.get("postal_code", "").strip()
        country = request.POST.get("country", "India").strip()
        payment_method = request.POST.get("payment_method", "COD")
        order_notes = request.POST.get("order_notes", "").strip()
        save_address = request.POST.get("save_address") == "1"

        if saved_address_id and request.user.is_authenticated:
            try:
                addr = Address.objects.get(pk=saved_address_id, user=request.user)
                full_name = addr.full_name
                phone = addr.phone_number
                street = addr.street_address
                apartment = addr.apartment
                city = addr.city
                state = addr.state
                postal_code = addr.postal_code
                country = addr.country
                email = request.user.email
            except Address.DoesNotExist:
                pass

        if not full_name or not street or not city or not postal_code or not phone:
            messages.error(request, "Please fill in all required shipping address fields.")
            return redirect("orders:checkout")

        if not email and request.user.is_authenticated:
            email = request.user.email

        # Atomic Order Placement & Inventory Deduction
        try:
            with transaction.atomic():
                # 1. Check stock for each item in cart
                for item in cart.items.select_related("product").all():
                    if item.quantity > item.product.stock_quantity:
                        raise ValueError(
                            f"Sorry, {item.product.title} only has {item.product.stock_quantity} left in stock."
                        )

                # 2. Create Order
                order = Order.objects.create(
                    order_number=Order.generate_order_number(),
                    user=request.user if request.user.is_authenticated else None,
                    customer_name=full_name,
                    customer_email=email,
                    customer_phone=phone,
                    shipping_address_line1=street,
                    shipping_address_line2=apartment,
                    shipping_city=city,
                    shipping_state=state,
                    shipping_postal_code=postal_code,
                    shipping_country=country,
                    subtotal=subtotal,
                    shipping_fee=shipping_fee,
                    total_amount=total_amount,
                    payment_method=payment_method,
                    payment_status="PAID" if payment_method in ["CARD", "UPI"] else "PENDING",
                    status="PROCESSING" if payment_method in ["CARD", "UPI"] else "PENDING",
                    order_notes=order_notes,
                )

                # 3. Create OrderItems & Decrement Stock
                for item in cart.items.select_related("product").all():
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        product_title_snapshot=item.product.title,
                        product_sku_snapshot=item.product.sku,
                        unit_price_snapshot=item.product.effective_price,
                        quantity=item.quantity,
                        line_total=item.line_total,
                    )
                    # Deduct inventory
                    item.product.stock_quantity -= item.quantity
                    item.product.is_in_stock = item.product.stock_quantity > 0
                    item.product.save(update_fields=["stock_quantity", "is_in_stock"])

                # 4. Save new address to address book if requested
                if save_address and request.user.is_authenticated:
                    Address.objects.create(
                        user=request.user,
                        full_name=full_name,
                        phone_number=phone,
                        street_address=street,
                        apartment=apartment,
                        city=city,
                        state=state,
                        postal_code=postal_code,
                        country=country,
                    )

                # 5. Clear Cart
                CartService.clear_cart(cart)

            return redirect("orders:order_success", order_number=order.order_number)

        except ValueError as e:
            messages.error(request, str(e))
            return redirect("cart:cart_detail")
        except Exception as e:
            messages.error(request, "An unexpected error occurred while placing your order. Please try again.")
            return redirect("orders:checkout")

    context = {
        "cart": cart,
        "items": cart.items.select_related("product__brand").all(),
        "subtotal": subtotal,
        "shipping_fee": shipping_fee,
        "total_amount": total_amount,
        "saved_addresses": saved_addresses,
    }
    return render(request, "orders/checkout.html", context)


def order_success_view(request, order_number):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"),
        order_number=order_number,
    )
    return render(request, "orders/order_success.html", {"order": order})


@login_required
def order_detail_view(request, order_number):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"),
        order_number=order_number,
        user=request.user,
    )
    return render(request, "orders/order_detail.html", {"order": order})


def order_invoice_view(request, order_number):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"),
        order_number=order_number,
    )
    # Security: Only owner or staff can view invoice
    if order.user and (not request.user.is_authenticated or (request.user != order.user and not request.user.is_staff)):
        messages.error(request, "You are not authorized to view this invoice.")
        return redirect("products:home")

    return render(request, "orders/invoice.html", {"order": order})
