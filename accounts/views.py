import bcrypt
import jwt
from uuid import UUID
from django.conf import settings
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from access.permissions import IsAuthenticatedCustom, has_access
from .models import User, TokenBlacklist
from .serializers import RegisterSerializer, LoginSerializer, UserSerializer, UserUpdateSerializer
from .authentication import issue_token_for_user

class RegisterView(APIView):
    def post(self, request):
        ser = RegisterSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = ser.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    def post(self, request):
        ser = LoginSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        email = ser.validated_data["email"]
        password = ser.validated_data["password"]

        user = User.objects.filter(email=email).first()
        if not user or not user.is_active:
            raise AuthenticationFailed("Invalid credentials")

        if not bcrypt.checkpw(password.encode("utf-8"), user.password_hash.encode("utf-8")):
            raise AuthenticationFailed("Invalid credentials")

        user.last_login_at = timezone.now()
        user.save(update_fields=["last_login_at"])

        token, payload = issue_token_for_user(user)
        return Response({"token": token, "token_type": "Bearer", "expires_at": payload["exp"]})

class LogoutView(APIView):
    permission_classes = [IsAuthenticatedCustom]

    def post(self, request):
        auth = request.headers.get("Authorization", "")
        token = auth.split()[-1] if auth else None
        if not token:
            return Response({"detail": "No token provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        except Exception:
            return Response({"detail": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)

        jti = payload.get("jti")
        exp = payload.get("exp")
        if not jti or not exp:
            return Response({"detail": "Invalid token payload"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            jti_uuid = UUID(str(jti))
        except Exception:
            return Response({"detail": "Invalid token payload"}, status=status.HTTP_400_BAD_REQUEST)

        expires_at = timezone.datetime.fromtimestamp(int(exp), tz=timezone.get_current_timezone())
        TokenBlacklist.objects.get_or_create(
            user=request.user,
            jti=jti_uuid,
            defaults={"expires_at": expires_at},
        )
        return Response({"detail": "Logged out"})

class MeView(APIView):
    permission_classes = [IsAuthenticatedCustom]

    def get(self, request):
        if not has_access(request.user, "profile", "read", owner_id=request.user.id):
            raise PermissionDenied("Forbidden")
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        if not has_access(request.user, "profile", "update", owner_id=request.user.id):
            raise PermissionDenied("Forbidden")

        ser = UserUpdateSerializer(data=request.data, partial=True)
        ser.is_valid(raise_exception=True)

        for k, v in ser.validated_data.items():
            setattr(request.user, k, v)
        request.user.save()
        return Response(UserSerializer(request.user).data)

    def delete(self, request):
        if not has_access(request.user, "profile", "delete", owner_id=request.user.id):
            raise PermissionDenied("Forbidden")

        request.user.is_active = False
        request.user.save(update_fields=["is_active"])

        # best-effort revoke current token
        try:
            LogoutView().post(request)
        except Exception:
            pass

        return Response({"detail": "Account deactivated"}, status=status.HTTP_200_OK)
