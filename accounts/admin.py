from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    CustomUser,
    AdminSidebarMenu,
    AdminMenuPermission,
)


# Custom User Admin
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    ordering = ("email",)
    list_display = (
        "email",
        "first_name",
        "last_name",
        "role",
        "is_active",
        "is_staff",
    )
    list_filter = (
        "role",
        "is_active",
        "is_superuser",
    )
    search_fields = (
        "email",
        "first_name",
        "last_name",
        "phone_number",
    )
    fieldsets = (
        (
            "Login Information",
            {
                "fields": ("email", "password"),
            },
        ),
        (
            "Personal Information",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "phone_number",
                    "role",
                ),
            },
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (
            "Important Dates",
            {
                "fields": (
                    "last_login",
                    "date_joined",
                    "updated_at",
                ),
            },
        ),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "first_name",
                    "last_name",
                    "password1",
                    "password2",
                    "role",
                    "is_active",
                    "is_staff",
                ),
            },
        ),
    )
    readonly_fields = (
        "last_login",
        "date_joined",
        "updated_at",
    )
    filter_horizontal = (
        "groups",
        "user_permissions",
    )


# =====================================================
# TABLE 1: ADMIN SIDEBAR MENU ADMIN
# =====================================================
@admin.register(AdminSidebarMenu)
class AdminSidebarMenuAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "parent",
        "sort_order",
        "is_visible",
    )
    list_filter = (
        "is_visible",
    )
    search_fields = (
        "name",
    )
    list_editable = (
        "sort_order",
        "is_visible",
    )
    ordering = ("sort_order", "id")


# =====================================================
# TABLE 2: ADMIN MENU PERMISSION ADMIN
# =====================================================
@admin.register(AdminMenuPermission)
class AdminMenuPermissionAdmin(admin.ModelAdmin):
    list_display = (
        "menu",
        "role",
        "can_view",
        "can_add",
        "can_edit",
        "can_delete",
        "can_export",
    )
    list_filter = (
        "role",
        "can_view",
        "can_add",
        "can_edit",
        "can_delete",
        "can_export",
    )
    search_fields = (
        "menu__name",
    )
    list_editable = (
        "can_view",
        "can_add",
        "can_edit",
        "can_delete",
        "can_export",
    )
    ordering = ("menu", "role")


# TimeCraft Admin Branding
admin.site.site_header = "TimeCraft Administration"
admin.site.site_title = "TimeCraft Admin"
admin.site.index_title = "TimeCraft Management Dashboard"
