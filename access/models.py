from django.db import models

class Role(models.Model):
    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=128)

    def __str__(self):
        return self.code

class BusinessElement(models.Model):
    code = models.CharField(max_length=128, unique=True)
    name = models.CharField(max_length=256)

    def __str__(self):
        return self.code

class AccessRule(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="rules")
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE, related_name="rules")

    can_read = models.BooleanField(default=False)          # читать свои
    can_read_all = models.BooleanField(default=False)      # читать все

    can_create = models.BooleanField(default=False)

    can_update = models.BooleanField(default=False)        # обновлять свои
    can_update_all = models.BooleanField(default=False)    # обновлять все

    can_delete = models.BooleanField(default=False)        # удалять свои
    can_delete_all = models.BooleanField(default=False)    # удалять все

    class Meta:
        unique_together = ("role", "element")

    def __str__(self):
        return f"{self.role.code}:{self.element.code}"
