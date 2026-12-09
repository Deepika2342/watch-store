from django.test import TestCase, Client
from django.urls import reverse
from django.core import mail
from accounts.models import CustomUser


class AuthenticationAndGoogleOAuthTests(TestCase):
    def setUp(self):
        self.client = Client(HTTP_HOST="127.0.0.1:8000")

    def test_custom_user_creation(self):
        """Verify CustomUser creation and manager methods."""
        user = CustomUser.objects.create_user(
            email="testuser@example.com",
            password="StrongPassword123!",
            first_name="Jane",
            last_name="Doe",
        )
        self.assertEqual(user.email, "testuser@example.com")
        self.assertEqual(user.first_name, "Jane")
        self.assertEqual(user.last_name, "Doe")
        self.assertTrue(user.check_password("StrongPassword123!"))
        self.assertFalse(user.is_staff)

    def test_custom_superuser_creation(self):
        """Verify CustomUser superuser creation."""
        admin = CustomUser.objects.create_superuser(
            email="admin@example.com",
            password="AdminPassword123!",
            first_name="Admin",
            last_name="User",
        )
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_home_redirect_unauthenticated(self):
        """Unauthenticated visitor to / should be redirected to signup."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("account_signup"), response.headers["Location"])

    def test_home_redirect_authenticated(self):
        """Authenticated user visiting / should be redirected to dashboard."""
        user = CustomUser.objects.create_user(
            email="logged_in@example.com",
            password="PassWord123!",
            first_name="John",
        )
        self.client.force_login(user)
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("dashboard"), response.headers["Location"])

    def test_signup_page_rendered_with_custom_fields(self):
        """Signup page renders custom form fields (first_name, last_name, phone)."""
        response = self.client.get(reverse("account_signup"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn('name="first_name"', content)
        self.assertIn('name="last_name"', content)
        self.assertIn('name="phone_number"', content)
        self.assertIn('name="email"', content)

    def test_login_page_renders_cleanly(self):
        """Login page renders with Google button and email login form."""
        response = self.client.get(reverse("account_login"))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn("Welcome back", content)
        self.assertIn("Continue with Google", content)

    def test_google_login_oauth_url(self):
        """Google OAuth login endpoint generates proper Google authorization redirect."""
        response = self.client.get(reverse("google_login"))
        self.assertEqual(response.status_code, 302)
        location = response.headers["Location"]
        self.assertIn("accounts.google.com/o/oauth2/v2/auth", location)
        self.assertIn("588522397650-0gpl22fbklnnjid3ndvsa9sf8in0duff.apps.googleusercontent.com", location)
        self.assertIn(
            "redirect_uri=http%3A%2F%2F127.0.0.1%3A8000%2Faccounts%2Fgoogle%2Flogin%2Fcallback%2F",
            location,
        )

    def test_dashboard_access_control(self):
        """Dashboard requires login; renders user details when logged in."""
        # Unauthenticated
        res = self.client.get(reverse("dashboard"))
        self.assertEqual(res.status_code, 302)
        self.assertIn(reverse("account_login"), res.headers["Location"])

        # Authenticated
        user = CustomUser.objects.create_user(
            email="dash_user@example.com",
            password="Password123!",
            first_name="Deepika",
            last_name="Devi",
        )
        self.client.force_login(user)
        res_auth = self.client.get(reverse("dashboard"))
        self.assertEqual(res_auth.status_code, 200)
        self.assertIn("Welcome, Deepika!", res_auth.content.decode())

    def test_email_sending_configuration(self):
        """Ensure mail sending does not crash and sends to outbox."""
        mail.send_mail(
            "Verification Code",
            "Your code is 123456",
            None,
            ["recipient@example.com"],
        )
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, "Verification Code")

    def test_registration_with_email_otp_verification(self):
        """Registering sends an email OTP and verifying activates the account."""
        import re
        from allauth.account.models import EmailAddress

        # 1. User signs up
        response = self.client.post(
            reverse("account_signup"),
            {
                "email": "newuser@example.com",
                "password1": "SecurePass123!",
                "password2": "SecurePass123!",
                "first_name": "New",
                "last_name": "User",
                "phone_number": "9876543210",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("account_email_verification_sent"), response.headers["Location"])

        # OTP email should be sent
        self.assertEqual(len(mail.outbox), 1)
        email_body = mail.outbox[0].body
        self.assertIn("Verification OTP", mail.outbox[0].subject)

        # Extract 6-digit OTP
        otp_match = re.search(r"\b([0-9]{6})\b", email_body)
        self.assertIsNotNone(otp_match)
        otp_code = otp_match.group(1)

        # 2. Enter OTP on confirmation page
        confirm_res = self.client.post(
            reverse("account_email_verification_sent"),
            {
                "action": "verify",
                "code": otp_code,
            },
        )
        self.assertEqual(confirm_res.status_code, 302)
        self.assertIn(reverse("dashboard"), confirm_res.headers["Location"])

        # Check user is verified in DB
        email_record = EmailAddress.objects.get(email="newuser@example.com")
        self.assertTrue(email_record.verified)

    def test_login_by_code_otp_flow(self):
        """Requesting login code sends OTP and confirms login successfully."""
        import re
        from allauth.account.models import EmailAddress

        user = CustomUser.objects.create_user(
            email="otp_login_user@example.com",
            password="SecurePass123!",
            first_name="Otp",
            last_name="User",
        )
        EmailAddress.objects.create(
            user=user,
            email="otp_login_user@example.com",
            verified=True,
            primary=True,
        )

        mail.outbox = []

        # Request login code
        res_req = self.client.post(
            reverse("account_request_login_code"),
            {"email": "otp_login_user@example.com"},
        )
        self.assertEqual(res_req.status_code, 302)
        self.assertIn(reverse("account_confirm_login_code"), res_req.headers["Location"])

        self.assertEqual(len(mail.outbox), 1)
        otp_match = re.search(r"\b([0-9]{6})\b", mail.outbox[0].body)
        self.assertIsNotNone(otp_match)
        otp_code = otp_match.group(1)

        # Confirm code
        res_conf = self.client.post(
            reverse("account_confirm_login_code"),
            {
                "action": "verify",
                "code": otp_code,
            },
        )
        self.assertEqual(res_conf.status_code, 302)
        self.assertIn(reverse("dashboard"), res_conf.headers["Location"])
