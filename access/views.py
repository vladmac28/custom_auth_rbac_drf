from rest_framework import viewsets
from .models import AccessRule, Role, BusinessElement
from .serializers import AccessRuleSerializer, RoleSerializer, BusinessElementSerializer
from .permissions import IsAuthenticatedCustom, IsAdminRole

class AccessRuleViewSet(viewsets.ModelViewSet):
    queryset = AccessRule.objects.select_related("role", "element").all().order_by("id")
    serializer_class = AccessRuleSerializer
    permission_classes = [IsAuthenticatedCustom, IsAdminRole]

class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all().order_by("id")
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticatedCustom, IsAdminRole]

class BusinessElementViewSet(viewsets.ModelViewSet):
    queryset = BusinessElement.objects.all().order_by("id")
    serializer_class = BusinessElementSerializer
    permission_classes = [IsAuthenticatedCustom, IsAdminRole]
