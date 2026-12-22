from django import template

from ..rendering import configuration, editing

register = template.Library()


@register.simple_tag(takes_context=True)
def plandalf_sitewide(context):
    request = context["request"]
    if not editing(request) and (config := configuration(request)) and config.sitewide:
        return config.host
    return ""
