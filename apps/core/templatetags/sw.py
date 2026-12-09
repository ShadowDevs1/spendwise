from django import template

from apps.core.money import format_money

register = template.Library()


@register.filter
def money(value, currency="PKR"):
    """{{ amount|money:currency }} -> 'Rs 12,500.00'. Empty value shows a dash."""
    if value is None or value == "":
        return "—"
    return format_money(value, currency or "PKR")


@register.filter
def get_item(mapping, key):
    return mapping.get(key)
