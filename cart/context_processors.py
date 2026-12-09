from .services import CartService


def cart_context(request):
    """Provides cart summary to all templates globally."""
    try:
        cart = CartService.get_cart(request)
        return {
            "cart": cart,
            "cart_total_items": cart.total_items if cart else 0,
            "cart_subtotal": cart.subtotal if cart else 0,
        }
    except Exception:
        return {
            "cart": None,
            "cart_total_items": 0,
            "cart_subtotal": 0,
        }

