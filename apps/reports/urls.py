from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("reports/", views.summary, name="summary"),
    path("reports/export.csv", views.export_csv, name="export_csv"),
]
