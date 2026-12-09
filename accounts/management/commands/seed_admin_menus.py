from django.core.management.base import BaseCommand
from django.db import transaction
from accounts.models import AdminSidebarMenu, AdminMenuPermission


class Command(BaseCommand):
    help = "Seed initial admin sidebar menus and permissions for ADMIN and USER roles"

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Seeding Admin Sidebar Menus and Role Permissions...")

        # Structure: (name, sort_order, parent_name, admin_perms, user_perms)
        # perms: (can_view, can_add, can_edit, can_delete, can_export)
        menu_hierarchy = [
            # 13 Admin Main Menu items matching the Watch Store Admin Panel
            ("Dashboard", 1, None, (True, False, False, False, True), (False, False, False, False, False)),
            ("Products", 2, None, (True, True, True, True, True), (False, False, False, False, False)),
            ("Watch Categories", 3, None, (True, True, True, True, False), (False, False, False, False, False)),
            ("Cart", 4, None, (True, False, True, True, False), (False, False, False, False, False)),
            ("Orders", 5, None, (True, False, True, False, True), (False, False, False, False, False)),
            ("Customers / Accounts", 6, None, (True, False, True, False, True), (False, False, False, False, False)),
            ("Payments", 7, None, (True, False, True, False, True), (False, False, False, False, False)),
            ("Inventory", 8, None, (True, False, True, False, True), (False, False, False, False, False)),
            ("Reviews & Ratings", 9, None, (True, False, False, True, False), (False, False, False, False, False)),
            ("Banners", 10, None, (True, True, True, True, False), (False, False, False, False, False)),
            ("Coupons & Offers", 11, None, (True, True, True, True, False), (False, False, False, False, False)),
            ("Reports", 12, None, (True, False, False, False, True), (False, False, False, False, False)),
            ("Settings", 13, None, (True, True, True, True, True), (False, False, False, False, False)),

            # Storefront & User-specific Panel items
            ("Storefront", 14, None, (False, False, False, False, False), (True, False, False, False, False)),
            ("My Account", 15, None, (False, False, False, False, False), (True, False, True, False, False)),
            ("My Orders", 16, None, (False, False, False, False, False), (True, False, False, False, False)),
            ("Shopping Bag", 17, None, (False, False, False, False, False), (True, True, True, True, False)),
        ]

        # Hide legacy admin menu names so only the 13 main menu items appear for ADMIN
        legacy_admin_menus = [
            "Watches & Catalog",
            "Orders Management",
            "Customer Management",
            "Customer Reviews",
            "Menu & Permissions",
        ]
        AdminMenuPermission.objects.filter(menu__name__in=legacy_admin_menus, role="ADMIN").update(can_view=False)

        # Phase 1: Create or update top-level menus
        menu_objs = {}
        for name, sort_order, parent_name, _, _ in menu_hierarchy:
            if parent_name is None:
                menu, created = AdminSidebarMenu.objects.get_or_create(
                    name=name,
                    parent=None,
                    defaults={"sort_order": sort_order, "is_visible": True},
                )
                if not created and (menu.sort_order != sort_order or not menu.is_visible):
                    menu.sort_order = sort_order
                    menu.is_visible = True
                    menu.save(update_fields=["sort_order", "is_visible"])
                menu_objs[name] = menu

        # Phase 2: Create submenus
        for name, sort_order, parent_name, _, _ in menu_hierarchy:
            if parent_name is not None:
                parent_menu = menu_objs.get(parent_name)
                menu, _ = AdminSidebarMenu.objects.get_or_create(
                    name=name,
                    parent=parent_menu,
                    defaults={"sort_order": sort_order, "is_visible": True},
                )
                menu_objs[name] = menu

        # Phase 3: Set role permissions
        created_perms = 0
        for name, _, _, admin_perms, user_perms in menu_hierarchy:
            menu = menu_objs.get(name)
            if not menu:
                continue

            # ADMIN permissions
            AdminMenuPermission.objects.update_or_create(
                menu=menu,
                role="ADMIN",
                defaults={
                    "can_view": admin_perms[0],
                    "can_add": admin_perms[1],
                    "can_edit": admin_perms[2],
                    "can_delete": admin_perms[3],
                    "can_export": admin_perms[4],
                },
            )

            # USER permissions
            AdminMenuPermission.objects.update_or_create(
                menu=menu,
                role="USER",
                defaults={
                    "can_view": user_perms[0],
                    "can_add": user_perms[1],
                    "can_edit": user_perms[2],
                    "can_delete": user_perms[3],
                    "can_export": user_perms[4],
                },
            )
            created_perms += 2

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully seeded {len(menu_objs)} menus and {created_perms} role permissions!"
            )
        )

