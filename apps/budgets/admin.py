from django.contrib import admin

from .models import Budget


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ("month", "category", "amount", "user")
    list_filter = ("month",)
    search_fields = ("user__email",)
