from django.db import transaction
from .models import Cart, CartItem
from products.models import Product


class CartService:
    @classmethod
    def get_cart(cls, request):
        if not hasattr(request, "user"):
            return None

        if request.user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(user=request.user)
            # If guest had a session cart before logging in, merge it
            session_key = request.session.session_key
            if session_key:
                guest_cart = Cart.objects.filter(session_key=session_key, user__isnull=True).first()
                if guest_cart:
                    cls.merge_carts(guest_cart, cart)
            return cart
        else:
            if not request.session.session_key:
                request.session.save()
            session_key = request.session.session_key
            cart, _ = Cart.objects.get_or_create(session_key=session_key, user__isnull=True)
            return cart

    @classmethod
    @transaction.atomic
    def add_item(cls, cart, product, quantity=1):
        if not product.is_active or product.stock_quantity <= 0:
            return False, "This watch is currently out of stock."

        quantity = int(quantity)
        if quantity <= 0:
            return False, "Quantity must be at least 1."

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={"quantity": quantity},
        )

        if not created:
            new_qty = cart_item.quantity + quantity
            if new_qty > product.stock_quantity:
                cart_item.quantity = product.stock_quantity
                cart_item.save()
                return True, f"Quantity adjusted to available stock ({product.stock_quantity})."
            else:
                cart_item.quantity = new_qty
                cart_item.save()

        return True, f"Added {product.title} to your bag."

    @classmethod
    @transaction.atomic
    def update_item(cls, cart, product_id, quantity):
        quantity = int(quantity)
        try:
            cart_item = CartItem.objects.get(cart=cart, product_id=product_id)
        except CartItem.DoesNotExist:
            return False, "Item not found in bag."

        if quantity <= 0:
            cart_item.delete()
            return True, "Item removed from bag."

        if quantity > cart_item.product.stock_quantity:
            cart_item.quantity = cart_item.product.stock_quantity
            cart_item.save()
            return True, f"Limited to maximum available stock ({cart_item.product.stock_quantity})."

        cart_item.quantity = quantity
        cart_item.save()
        return True, "Cart updated."

    @classmethod
    @transaction.atomic
    def remove_item(cls, cart, product_id):
        CartItem.objects.filter(cart=cart, product_id=product_id).delete()
        return True, "Item removed."

    @classmethod
    @transaction.atomic
    def clear_cart(cls, cart):
        cart.items.all().delete()

    @classmethod
    @transaction.atomic
    def merge_carts(cls, source_cart, target_cart):
        for item in source_cart.items.all():
            target_item, created = CartItem.objects.get_or_create(
                cart=target_cart,
                product=item.product,
                defaults={"quantity": item.quantity},
            )
            if not created:
                target_item.quantity = min(
                    target_item.quantity + item.quantity,
                    item.product.stock_quantity,
                )
                target_item.save()
        source_cart.delete()

