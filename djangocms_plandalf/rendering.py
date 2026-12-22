from cms.toolbar.utils import get_toolbar_from_request
from django.contrib.sites.shortcuts import get_current_site

from .hosts import HOST
from .models import PlandalfSettings


def editing(request):
    match = getattr(request, "resolver_match", None)
    if (
        match
        and "admin" in match.app_names
        and match.url_name != "cms_placeholder_render_object_preview"
    ):
        return True
    toolbar = get_toolbar_from_request(request)
    return toolbar.edit_mode_active or toolbar.structure_mode_active


def configuration(request):
    if not hasattr(request, "_plandalf_settings"):
        site = getattr(request, "site", None) or get_current_site(request)
        obj = PlandalfSettings.objects.filter(site=site).first() or PlandalfSettings(
            site=site
        )
        request._plandalf_settings = (
            obj if len(obj.host) <= 253 and HOST.fullmatch(obj.host) else None
        )
    return request._plandalf_settings
