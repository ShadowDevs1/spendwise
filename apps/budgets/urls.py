from django.urls import path

from . import views

app_name = "budgets"

urlpatterns = [
    path("budgets/", views.budget_list, name="list"),
    path("budgets/new/", views.budget_create, name="create"),
    path("budgets/<int:pk>/edit/", views.budget_edit, name="edit"),
    path("budgets/<int:pk>/delete/", views.budget_delete, name="delete"),
]
