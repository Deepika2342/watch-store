from allauth.account.adapter import DefaultAccountAdapter
from django.urls import reverse


class CustomAccountAdapter(DefaultAccountAdapter):
    def get_login_redirect_url(self, request):
        user = request.user
        if user and user.is_authenticated:
            if getattr(user, "role", "") == "ADMIN" or user.is_staff or user.is_superuser:
                return reverse("admin_dashboard")
            return reverse("dashboard")
        return "/"
