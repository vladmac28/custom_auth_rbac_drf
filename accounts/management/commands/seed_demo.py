import bcrypt
from django.core.management.base import BaseCommand
from django.db import transaction
from access.models import Role, BusinessElement, AccessRule
from accounts.models import User

class Command(BaseCommand):
    help = "Seeds demo roles/elements/rules and demo users."

    @transaction.atomic
    def handle(self, *args, **options):
        admin_role, _ = Role.objects.get_or_create(code="admin", defaults={"name": "Administrator"})
        manager_role, _ = Role.objects.get_or_create(code="manager", defaults={"name": "Manager"})
        user_role, _ = Role.objects.get_or_create(code="user", defaults={"name": "User"})

        elements = [
            ("access_rules", "Access Rules Management"),
            ("profile", "User Profile"),
            ("mock_orders", "Mock Orders"),
            ("mock_products", "Mock Products"),
        ]
        element_objs = {}
        for code, name in elements:
            element_objs[code], _ = BusinessElement.objects.get_or_create(code=code, defaults={"name": name})

        def set_rule(role, element_code, **flags):
            element = element_objs[element_code]
            rule, _ = AccessRule.objects.get_or_create(role=role, element=element)
            for k, v in flags.items():
                setattr(rule, k, v)
            rule.save()

        # Admin: full access everywhere
        for code, _ in elements:
            set_rule(
                admin_role, code,
                can_read=True, can_read_all=True,
                can_create=True,
                can_update=True, can_update_all=True,
                can_delete=True, can_delete_all=True
            )

        # Manager: read all mock data, manage own profile, no access_rules editing
        set_rule(manager_role, "profile", can_read=True, can_update=True, can_delete=True)
        set_rule(manager_role, "mock_orders", can_read=True, can_read_all=True, can_create=True, can_update=True, can_update_all=True)
        set_rule(manager_role, "mock_products", can_read=True, can_read_all=True)
        set_rule(manager_role, "access_rules", can_read=False)

        # User: own profile + own orders; products readable
        set_rule(user_role, "profile", can_read=True, can_update=True, can_delete=True)
        set_rule(user_role, "mock_orders", can_read=True, can_create=True, can_update=True, can_delete=True)
        set_rule(user_role, "mock_products", can_read=True, can_read_all=True)

        def create_user(email, role, first, last, password):
            u = User.objects.filter(email=email).first()
            if u:
                return u
            pw_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            return User.objects.create(
                email=email,
                first_name=first,
                last_name=last,
                middle_name="",
                role=role,
                password_hash=pw_hash,
            )

        create_user("admin@example.com", admin_role, "Admin", "User", "Admin123!")
        create_user("manager@example.com", manager_role, "Manager", "User", "Manager123!")
        create_user("user@example.com", user_role, "Regular", "User", "User123!")

        self.stdout.write(self.style.SUCCESS("Seed complete. Demo users created."))
