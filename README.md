# Custom Auth + RBAC (Django REST Framework + Postgres)

Тестовое: **своя** аутентификация (bcrypt + JWT) и **своя** авторизация (RBAC + таблицы правил доступа).  
Не используем `django.contrib.auth` и стандартные Permissions/Groups.

## 1) Как устроена аутентификация

- `POST /api/auth/login/` возвращает JWT (Bearer token).
- В токене: `sub` (user_id), `jti` (uuid), `iat`, `exp`.
- Каждый запрос с `Authorization: Bearer <token>` проходит через `CustomJWTAuthentication`:
  1. проверка подписи токена
  2. проверка `exp`
  3. проверка, что `jti` не отозван (таблица `TokenBlacklist`)
  4. загрузка пользователя и присваивание `request.user`

**Logout** = добавление `jti` в `TokenBlacklist`.

Soft delete пользователя: `is_active=False` (после этого логин невозможен).

## 2) Как устроена авторизация (RBAC)

Таблицы:

- `roles` — роли (`admin`, `manager`, `user`)
- `business_elements` — ресурсы/блоки (`profile`, `mock_orders`, `mock_products`, `access_rules`)
- `access_rules` — права роли на ресурс

Правила:

- `*_all` = доступ ко всем объектам (например `read_all`)
- без `_all` = доступ только к объектам, где `owner_id == request.user.id`

## 3) Эндпоинты

### Auth
- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/auth/logout/`
- `GET /api/auth/me/`
- `PATCH /api/auth/me/`
- `DELETE /api/auth/me/` (soft delete)

### Управление RBAC (только роль `admin`)
- `GET/POST/PATCH/DELETE /api/access/rules/`
- `GET/POST/PATCH/DELETE /api/access/roles/`
- `GET/POST/PATCH/DELETE /api/access/elements/`

### Mock бизнес-объекты (таблиц нет)
- `GET/POST /api/mock/orders/`
- `GET/PATCH/DELETE /api/mock/orders/<id>/`
- `GET /api/mock/products/`

Ошибки:
- **401** если пользователь не определён (нет токена / токен невалиден)
- **403** если пользователь определён, но доступа нет

## 4) Запуск через Docker (рекомендовано)

1) Создай `.env`:
```bash
cp .env.example .env
```

2) Запусти:
```bash
docker compose up --build
```

При старте автоматически:
- `python manage.py migrate`
- `python manage.py seed_demo`
- `runserver`

Health:
- `http://127.0.0.1:8000/health/`

## 5) Demo пользователи

После `seed_demo`:

- admin: `admin@example.com` / `Admin123!`
- manager: `manager@example.com` / `Manager123!`
- user: `user@example.com` / `User123!`

## 6) Быстрый пример запросов

Login:
```bash
curl -s -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"Admin123!"}'
```

Дальше:
```bash
TOKEN="...jwt..."
curl -s http://127.0.0.1:8000/api/access/rules/ \
  -H "Authorization: Bearer $TOKEN"
```
