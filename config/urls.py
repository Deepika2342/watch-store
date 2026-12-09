from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from django.conf import settings
from django.conf.urls.static import static
from products.views import home_view


def home(request):
    if request.user.is_authenticated:
        if getattr(request.user, "role", "") == "ADMIN" or request.user.is_superuser or request.user.is_staff:
            return redirect("admin_dashboard")
        return redirect("dashboard")
    return redirect("account_signup")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("", include("accounts.urls")),
    path("cart/", include("cart.urls")),
    path("orders/", include("orders.urls")),
    path("store/", home_view, name="store_home"),
    path("", include("products.urls")),
    path("", home, name="home"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
