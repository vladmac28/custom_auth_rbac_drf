import uuid
from django.db import models
from django.utils import timezone
from access.models import Role

class User(models.Model):
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    middle_name = models.CharField(max_length=150, blank=True, default="")
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=200)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="users")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.email

class TokenBlacklist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="blacklisted_tokens")
    jti = models.UUIDField(default=uuid.uuid4, db_index=True)
    blacklisted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        indexes = [models.Index(fields=["jti"])]

    def is_expired(self):
        return timezone.now() >= self.expires_at
