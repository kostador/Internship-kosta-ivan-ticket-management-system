
from django.contrib import admin
from django.urls import path,include
from accounts.views import LoginView
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    path("api/token/",LoginView.as_view(),name="login"),

    path("api/auth/", include ("accounts.urls")),

    path("api/",include("tickets.urls")),

    path("api/", include("sprints.urls")),

    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),

    path("api/docs/", SpectacularSwaggerView.as_view(url_name='schema'),
         name="swagger-ui",
    ),
]
