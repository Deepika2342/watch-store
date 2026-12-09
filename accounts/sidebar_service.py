from .models import AdminSidebarMenu, AdminMenuPermission


def get_user_role(user):
    if not user or not user.is_authenticated:
        return "USER"
    if user.is_superuser or user.is_staff:
        return "ADMIN"
    return getattr(user, "role", "USER") or "USER"


def get_dynamic_sidebar(user):
    """
    Dynamically generates the sidebar menu tree from the database
    based on the user's role permissions (can_view = True).
    """
    role = get_user_role(user)

    # Permitted menu IDs where can_view is True for this role
    permitted_menu_ids = set(
        AdminMenuPermission.objects.filter(
            role=role,
            can_view=True,
        ).values_list("menu_id", flat=True)
    )

    # Top-level visible menus
    top_menus = AdminSidebarMenu.objects.filter(
        id__in=permitted_menu_ids,
        is_visible=True,
        parent__isnull=True,
    ).order_by("sort_order", "id")

    sidebar = []
    for menu in top_menus:
        submenus = AdminSidebarMenu.objects.filter(
            id__in=permitted_menu_ids,
            is_visible=True,
            parent=menu,
        ).order_by("sort_order", "id")

        sidebar.append({
            "id": menu.id,
            "name": menu.name,
            "url": menu.url,
            "icon": menu.icon,
            "has_submenus": submenus.exists(),
            "submenus": [
                {
                    "id": sub.id,
                    "name": sub.name,
                    "url": sub.url,
                    "icon": sub.icon,
                }
                for sub in submenus
            ],
        })

    return sidebar

