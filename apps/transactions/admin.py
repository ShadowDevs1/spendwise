from django.contrib import admin

from .models import Category, Transaction


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "user", "color")
    list_filter = ("kind",)
    search_fields = ("name", "user__email")

    def get_readonly_fields(self, request, obj=None):
        return ("kind",) if obj else ()


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("date", "kind", "amount", "category", "user", "description")
    list_filter = ("kind", "date")
    search_fields = ("description", "user__email")
    date_hierarchy = "date"
