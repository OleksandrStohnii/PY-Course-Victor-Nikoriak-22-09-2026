"""JWT для API нотаток (урок 41): видача токенів з обмеженням спроб.

`TokenObtainPairView` з djangorestframework-simplejwt: POST username + password → access і refresh.
Без обмеження частоти цей ендпоінт — ідеальна ціль для перебору паролів (OWASP A07).
"""
from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


@extend_schema_view(post=extend_schema(
    summary="Отримати JWT-токени",
    description="Обмінює `username` і `password` на пару токенів: `access` (5 хвилин) — у заголовок "
                "`Authorization: Bearer <access>`, `refresh` (1 день) — для POST /api/token/refresh/. "
                "Не більше 5 спроб за хвилину з однієї адреси.",
    responses={
        400: OpenApiResponse(description="Немає поля `username` або `password`."),
        401: OpenApiResponse(description="Неправильний логін або пароль (або користувач неактивний)."),
        429: OpenApiResponse(description="Більше 5 спроб за хвилину — зачекайте (заголовок Retry-After)."),
    },
))
class ThrottledTokenObtainPairView(TokenObtainPairView):
    """Не більше 5 спроб входу за хвилину з однієї адреси (REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["login"])."""
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


@extend_schema_view(post=extend_schema(
    summary="Оновити access-токен",
    description="Приймає `refresh` і повертає новий `access`, не питаючи пароль. "
                "Поведінка — як у TokenRefreshView з djangorestframework-simplejwt; клас тут лише додає опис для Swagger.",
    responses={
        400: OpenApiResponse(description="Немає поля `refresh`."),
        401: OpenApiResponse(description="Refresh-токен недійсний або прострочений."),
    },
))
class DocumentedTokenRefreshView(TokenRefreshView):
    """TokenRefreshView без змін — з описом для OpenAPI-схеми."""
