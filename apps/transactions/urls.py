from django.urls import path

from . import views

app_name = "transactions"

urlpatterns = [
    path("transactions/", views.transaction_list, name="list"),
    path("transactions/new/", views.transaction_create, name="create"),
    path("transactions/<int:pk>/edit/", views.transaction_edit, name="edit"),
    path("transactions/<int:pk>/delete/", views.transaction_delete, name="delete"),
    path("categories/", views.category_list, name="category_list"),
    path("categories/new/", views.category_create, name="category_create"),
    path("categories/<int:pk>/edit/", views.category_edit, name="category_edit"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),
]
