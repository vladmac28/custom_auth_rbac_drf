from django.urls import path, include
from django.http import HttpResponse

urlpatterns = [
    path("api/auth/", include("accounts.urls")),
    path("api/access/", include("access.urls")),
    path("api/mock/", include("mockapp.urls")),
    path("health/", lambda request: HttpResponse("ok")),
]
