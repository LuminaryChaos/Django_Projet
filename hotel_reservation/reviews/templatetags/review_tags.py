from django import template
from builtins import getattr as builtins_getattr

register = template.Library()


@register.filter(name='getattr')
def getattr_filter(obj, attr):
    """Get an attribute from an object dynamically."""
    return builtins_getattr(obj, attr, None)
