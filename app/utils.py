from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed, NotAuthenticated, PermissionDenied

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        return Response({"detail": "Internal server error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    if isinstance(exc, (AuthenticationFailed, NotAuthenticated)):
        response.status_code = status.HTTP_401_UNAUTHORIZED
        response.data = {"detail": response.data.get("detail", "Unauthorized")}
        return response

    if isinstance(exc, PermissionDenied):
        response.status_code = status.HTTP_403_FORBIDDEN
        response.data = {"detail": response.data.get("detail", "Forbidden")}
        return response

    return response
