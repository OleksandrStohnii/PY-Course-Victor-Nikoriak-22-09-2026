from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include
from debug_toolbar.toolbar import debug_toolbar_urls
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from hello_app.api import NoteViewSet
from hello_project.health import health
from hello_app.auth_api import DocumentedTokenRefreshView, ThrottledTokenObtainPairView

# REST API (урок 36): роутер будує /api/notes/ і /api/notes/<id>/ з NoteViewSet
router = DefaultRouter()
router.register("notes", NoteViewSet, basename="note")

urlpatterns = [
    path("health/", health, name="health"),                  # урок 50: перевірка для Docker і nginx
    path("admin/", admin.site.urls),
    # Django built-in auth: login, logout, password change
    path("accounts/", include("django.contrib.auth.urls")),
    path("api/token/", ThrottledTokenObtainPairView.as_view(), name="token_obtain_pair"),   # урок 41: JWT
    path("api/token/refresh/", DocumentedTokenRefreshView.as_view(), name="token_refresh"),
    path("api/", include(router.urls)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    # Swagger UI і ReDoc над тією самою схемою: summary/description — з extend_schema в api.py і auth_api.py
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("", include("hello_app.urls", namespace="hello_app")),
] + debug_toolbar_urls()
