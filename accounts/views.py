from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .sidebar_service import get_dynamic_sidebar
from orders.models import Order


@login_required
def dashboard(request):
    sidebar = get_dynamic_sidebar(request.user)
    orders = Order.objects.filter(user=request.user).prefetch_related("items__product").order_by("-created_at")[:5]

    context = {
        "sidebar": sidebar,
        "orders": orders,
    }
    return render(request, "accounts/dashboard.html", context)
