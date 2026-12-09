from django.core.management.base import BaseCommand
from accounts.models import CustomUser


class Command(BaseCommand):
    help = "Set role for a user (ADMIN or USER)"

    def add_arguments(self, parser):
        parser.add_argument("email", type=str, help="Email address of the user")
        parser.add_argument("role", type=str, choices=["ADMIN", "USER"], help="Role to assign (ADMIN or USER)")

    def handle(self, *args, **options):
        email = options["email"].strip().lower()
        role = options["role"].upper()

        try:
            user = CustomUser.objects.get(email=email)
            user.role = role
            if role == "ADMIN":
                user.is_staff = True
            user.save()
            self.stdout.write(self.style.SUCCESS(f"User '{email}' role updated to '{role}'!"))
        except CustomUser.DoesNotExist:
            self.stdout.write(self.style.ERROR(f"User with email '{email}' does not exist."))

