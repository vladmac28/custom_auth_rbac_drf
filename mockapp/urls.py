from django.urls import path
from .views import OrdersView, OrderDetailView, ProductsView

urlpatterns = [
    path("orders/", OrdersView.as_view()),
    path("orders/<int:order_id>/", OrderDetailView.as_view()),
    path("products/", ProductsView.as_view()),
]
