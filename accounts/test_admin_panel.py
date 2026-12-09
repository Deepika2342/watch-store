from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import CustomUser, AdminSidebarMenu, AdminMenuPermission
from accounts.sidebar_service import get_dynamic_sidebar


class DynamicAdminPanelAndRoleTests(TestCase):
    def setUp(self):
        self.client = Client()

        # Create Admin User
        self.admin_user = CustomUser.objects.create_user(
            email="admin@timecraft.com",
            password="AdminPass123!",
            first_name="Admin",
            last_name="Super",
            role="ADMIN",
            is_staff=True,
        )

        # Create Standard User
        self.standard_user = CustomUser.objects.create_user(
            email="customer@timecraft.com",
            password="UserPass123!",
            first_name="Customer",
            last_name="One",
            role="USER",
            is_staff=False,
        )

        # Create Sample Menu Hierarchy
        self.menu_dashboard = AdminSidebarMenu.objects.create(
            name="Dashboard",
            sort_order=1,
            is_visible=True,
        )

        self.menu_watches = AdminSidebarMenu.objects.create(
            name="Watches & Catalog",
            sort_order=2,
            is_visible=True,
        )

        self.menu_add_watch = AdminSidebarMenu.objects.create(
            name="Add New Watch",
            sort_order=1,
            is_visible=True,
            parent=self.menu_watches,
        )

        self.menu_account = AdminSidebarMenu.objects.create(
            name="My Account",
            sort_order=3,
            is_visible=True,
        )

        # Set Permissions
        # Dashboard: ADMIN can view, USER cannot
        AdminMenuPermission.objects.create(
            menu=self.menu_dashboard,
            role="ADMIN",
            can_view=True,
            can_export=True,
        )
        AdminMenuPermission.objects.create(
            menu=self.menu_dashboard,
            role="USER",
            can_view=False,
        )

        # Watches: ADMIN can view, USER cannot
        AdminMenuPermission.objects.create(
            menu=self.menu_watches,
            role="ADMIN",
            can_view=True,
            can_add=True,
        )
        AdminMenuPermission.objects.create(
            menu=self.menu_watches,
            role="USER",
            can_view=False,
        )

        # Add New Watch (Submenu): ADMIN can view
        AdminMenuPermission.objects.create(
            menu=self.menu_add_watch,
            role="ADMIN",
            can_view=True,
        )
        AdminMenuPermission.objects.create(
            menu=self.menu_add_watch,
            role="USER",
            can_view=False,
        )

        # My Account: USER can view, ADMIN cannot
        AdminMenuPermission.objects.create(
            menu=self.menu_account,
            role="ADMIN",
            can_view=False,
        )
        AdminMenuPermission.objects.create(
            menu=self.menu_account,
            role="USER",
            can_view=True,
        )

    def test_dynamic_sidebar_for_admin_role(self):
        """ADMIN sees Dashboard and Watches with submenus, but not My Account."""
        sidebar = get_dynamic_sidebar(self.admin_user)
        menu_names = [m["name"] for m in sidebar]

        self.assertIn("Dashboard", menu_names)
        self.assertIn("Watches & Catalog", menu_names)
        self.assertNotIn("My Account", menu_names)

        # Check submenus
        watches_menu = next(m for m in sidebar if m["name"] == "Watches & Catalog")
        submenu_names = [s["name"] for s in watches_menu["submenus"]]
        self.assertIn("Add New Watch", submenu_names)

    def test_dynamic_sidebar_for_user_role(self):
        """USER sees My Account, but cannot see Dashboard or Watches."""
        sidebar = get_dynamic_sidebar(self.standard_user)
        menu_names = [m["name"] for m in sidebar]

        self.assertIn("My Account", menu_names)
        self.assertNotIn("Dashboard", menu_names)
        self.assertNotIn("Watches & Catalog", menu_names)

    def test_admin_panel_access_security(self):
        """Unauthenticated and normal USER cannot access admin dashboard."""
        # Unauthenticated
        res = self.client.get(reverse("admin_dashboard"))
        self.assertEqual(res.status_code, 302)

        # Logged in as standard user
        self.client.force_login(self.standard_user)
        res_user = self.client.get(reverse("admin_dashboard"))
        self.assertEqual(res_user.status_code, 302)

        # Logged in as admin user
        self.client.force_login(self.admin_user)
        res_admin = self.client.get(reverse("admin_dashboard"))
        self.assertEqual(res_admin.status_code, 200)
        self.assertIn("Dashboard Overview", res_admin.content.decode())

    def test_admin_permissions_page_and_update(self):
        """Admin can view permissions page and update role permissions."""
        self.client.force_login(self.admin_user)
        res = self.client.get(reverse("admin_permissions"))
        self.assertEqual(res.status_code, 200)

        # Toggle USER permission for Dashboard to True
        perm = AdminMenuPermission.objects.get(menu=self.menu_dashboard, role="USER")
        self.assertFalse(perm.can_view)

        post_data = {
            "action": "save_permissions",
            f"perm_{perm.id}_view": "1",
        }
        res_update = self.client.post(reverse("admin_permissions"), post_data)
        self.assertEqual(res_update.status_code, 302)

        perm.refresh_from_db()
        self.assertTrue(perm.can_view)

        # Now standard user should see Dashboard dynamically in their sidebar!
        sidebar = get_dynamic_sidebar(self.standard_user)
        menu_names = [m["name"] for m in sidebar]
        self.assertIn("Dashboard", menu_names)

