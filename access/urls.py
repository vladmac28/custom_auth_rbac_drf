from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AccessRuleViewSet, RoleViewSet, BusinessElementViewSet

router = DefaultRouter()
router.register(r"rules", AccessRuleViewSet, basename="rules")
router.register(r"roles", RoleViewSet, basename="roles")
router.register(r"elements", BusinessElementViewSet, basename="elements")

urlpatterns = [
    path("", include(router.urls)),
]
