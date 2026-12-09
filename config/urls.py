"""Root URL configuration. Each feature app owns its own URLs."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("", include("apps.transactions.urls")),
    path("", include("apps.budgets.urls")),
    path("", include("apps.goals.urls")),
    path("", include("apps.reports.urls")),
]
