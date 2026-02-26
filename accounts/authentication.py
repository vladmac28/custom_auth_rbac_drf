import uuid
import jwt
from django.conf import settings
from django.utils import timezone
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import User, TokenBlacklist

class CustomJWTAuthentication(BaseAuthentication):
    """
    Custom JWT auth:
    - Authorization: Bearer <token>
    - payload: sub=user_id, jti, iat, exp
    - logout: stores jti in TokenBlacklist
    """

    keyword = "Bearer"

    def authenticate(self, request):
        auth = request.headers.get("Authorization")
        if not auth:
            return None

        parts = auth.split()
        if len(parts) != 2 or parts[0] != self.keyword:
            raise AuthenticationFailed("Invalid Authorization header. Expected: Bearer <token>")

        token = parts[1].strip()
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed("Token expired")
        except jwt.InvalidTokenError:
            raise AuthenticationFailed("Invalid token")

        user_id = payload.get("sub")
        jti = payload.get("jti")
        exp = payload.get("exp")
        if not user_id or not jti or not exp:
            raise AuthenticationFailed("Invalid token payload")

        try:
            jti_uuid = uuid.UUID(str(jti))
        except Exception:
            raise AuthenticationFailed("Invalid token payload")

        if TokenBlacklist.objects.filter(jti=jti_uuid).exists():
            raise AuthenticationFailed("Token has been revoked")

        user = User.objects.filter(id=user_id).first()
        if not user or not user.is_active:
            raise AuthenticationFailed("User not found or inactive")

        return (user, token)

def issue_token_for_user(user: User):
    import datetime
    now = timezone.now()
    exp_dt = now + datetime.timedelta(minutes=int(getattr(settings, "JWT_EXPIRE_MINUTES", 1440)))
    payload = {
        "sub": user.id,
        "jti": str(uuid.uuid4()),
        "iat": int(now.timestamp()),
        "exp": int(exp_dt.timestamp()),
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")
    return token, payload
