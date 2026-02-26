from rest_framework import serializers
from .models import Role, BusinessElement, AccessRule

class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "code", "name"]

class BusinessElementSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessElement
        fields = ["id", "code", "name"]

class AccessRuleSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)
    element = BusinessElementSerializer(read_only=True)
    role_id = serializers.PrimaryKeyRelatedField(source="role", queryset=Role.objects.all(), write_only=True)
    element_id = serializers.PrimaryKeyRelatedField(source="element", queryset=BusinessElement.objects.all(), write_only=True)

    class Meta:
        model = AccessRule
        fields = [
            "id",
            "role",
            "element",
            "role_id",
            "element_id",
            "can_read",
            "can_read_all",
            "can_create",
            "can_update",
            "can_update_all",
            "can_delete",
            "can_delete_all",
        ]
