from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from access.permissions import IsAuthenticatedCustom, has_access, get_rule

# In-memory mock data (no DB tables required)
MOCK_ORDERS = [
    {"id": 1, "title": "Order #1", "owner_id": 1},
    {"id": 2, "title": "Order #2", "owner_id": 2},
    {"id": 3, "title": "Order #3", "owner_id": 3},
]

MOCK_PRODUCTS = [
    {"id": 10, "title": "Course A", "owner_id": 1},
    {"id": 11, "title": "Course B", "owner_id": 2},
]

class OrdersView(APIView):
    permission_classes = [IsAuthenticatedCustom]

    def get(self, request):
        rule = get_rule(request.user, "mock_orders")
        if not rule or (not rule.can_read and not rule.can_read_all):
            raise PermissionDenied("Forbidden")

        if rule.can_read_all:
            return Response(MOCK_ORDERS)

        # only own
        data = [o for o in MOCK_ORDERS if int(o["owner_id"]) == int(request.user.id)]
        return Response(data)

    def post(self, request):
        if not has_access(request.user, "mock_orders", "create"):
            raise PermissionDenied("Forbidden")
        return Response({"detail": "Mock order created"}, status=status.HTTP_201_CREATED)

class OrderDetailView(APIView):
    permission_classes = [IsAuthenticatedCustom]

    def _get_obj(self, order_id):
        for o in MOCK_ORDERS:
            if int(o["id"]) == int(order_id):
                return o
        return None

    def get(self, request, order_id: int):
        obj = self._get_obj(order_id)
        if not obj:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        if not has_access(request.user, "mock_orders", "read", owner_id=obj["owner_id"]):
            raise PermissionDenied("Forbidden")
        return Response(obj)

    def patch(self, request, order_id: int):
        obj = self._get_obj(order_id)
        if not obj:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        if not has_access(request.user, "mock_orders", "update", owner_id=obj["owner_id"]):
            raise PermissionDenied("Forbidden")
        return Response({"detail": "Mock order updated"})

    def delete(self, request, order_id: int):
        obj = self._get_obj(order_id)
        if not obj:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        if not has_access(request.user, "mock_orders", "delete", owner_id=obj["owner_id"]):
            raise PermissionDenied("Forbidden")
        return Response({"detail": "Mock order deleted"}, status=status.HTTP_200_OK)

class ProductsView(APIView):
    permission_classes = [IsAuthenticatedCustom]

    def get(self, request):
        rule = get_rule(request.user, "mock_products")
        if not rule or (not rule.can_read and not rule.can_read_all):
            raise PermissionDenied("Forbidden")
        if rule.can_read_all:
            return Response(MOCK_PRODUCTS)

        data = [p for p in MOCK_PRODUCTS if int(p["owner_id"]) == int(request.user.id)]
        return Response(data)
