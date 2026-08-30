from django import template

register = template.Library()


@register.filter
def clp(value):
    """Formatea un entero como pesos chilenos: 150000 -> '$150.000'."""
    try:
        value = int(value)
    except (TypeError, ValueError):
        return value
    return f"${value:,}".replace(",", ".")
