from django.urls import path
from .views import dashboard
from . import admin_views

urlpatterns = [
    # Customer / User Dashboard
    path("dashboard/", dashboard, name="dashboard"),

    # Dynamic Admin Panel Routes
    path("admin-panel/", admin_views.admin_dashboard_view, name="admin_dashboard"),
    path("admin-panel/products/", admin_views.admin_products_view, name="admin_products"),
    path("admin-panel/products/add/", admin_views.admin_add_product_view, name="admin_add_product"),
    path("admin-panel/products/edit/<int:product_id>/", admin_views.admin_edit_product_view, name="admin_edit_product"),
    path("admin-panel/products/delete/<int:product_id>/", admin_views.admin_delete_product_view, name="admin_delete_product"),
    path("admin-panel/orders/", admin_views.admin_orders_view, name="admin_orders"),
    path("admin-panel/orders/update-status/<int:order_id>/", admin_views.admin_update_order_status_view, name="admin_update_order_status"),
    path("admin-panel/users/", admin_views.admin_users_view, name="admin_users"),
    path("admin-panel/users/toggle-role/<int:user_id>/", admin_views.admin_toggle_user_role_view, name="admin_toggle_user_role"),
    path("admin-panel/categories/", admin_views.admin_categories_view, name="admin_categories"),
    path("admin-panel/carts/", admin_views.admin_carts_view, name="admin_carts"),
    path("admin-panel/payments/", admin_views.admin_payments_view, name="admin_payments"),
    path("admin-panel/inventory/", admin_views.admin_inventory_view, name="admin_inventory"),
    path("admin-panel/reviews/", admin_views.admin_reviews_view, name="admin_reviews"),
    path("admin-panel/banners/", admin_views.admin_banners_view, name="admin_banners"),
    path("admin-panel/coupons/", admin_views.admin_coupons_view, name="admin_coupons"),
    path("admin-panel/reports/", admin_views.admin_reports_view, name="admin_reports"),
    path("admin-panel/settings/", admin_views.admin_settings_view, name="admin_settings"),
    path("admin-panel/permissions/", admin_views.admin_permissions_view, name="admin_permissions"),
]
