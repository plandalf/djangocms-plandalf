from cms.api import add_plugin, create_page
from cms.models import PageContent
from django.contrib.auth import get_user_model
from django.contrib.sites.models import Site
from djangocms_versioning.models import Version

from djangocms_plandalf.models import PlandalfSettings

HOST = "webflow-review-studio.plandalf.dev"
SLUG = "photography-course-bundle-ZJqYbR5lP36"


def page(user, title, slug):
    obj = create_page(title, "base.html", "en", slug=slug, created_by=user)
    content = PageContent.admin_manager.get(page=obj)
    try:
        version = Version.objects.get_for_content(content)
    except Version.DoesNotExist:
        version = Version.objects.create(content=content, created_by=user)
    return version, content.get_placeholders().get(slot="content")


def populate(user):
    site = Site.objects.get(pk=1)
    PlandalfSettings.objects.create(site=site, host=HOST)
    course, slot = page(user, "Aperture School", "aperture")
    add_plugin(
        slot,
        "PlandalfButton",
        "en",
        slug=SLUG,
        label="Join for $249",
        frame="slideout",
        size="compact",
        timer="aperture",
        alignment="center",
    )
    add_plugin(slot, "PlandalfCheckout", "en", slug=SLUG)
    add_plugin(slot, "PlandalfTimer", "en", slug="aperture", frame="bar")
    course.publish(user)
    plain, _ = page(user, "Plain content", "plain")
    plain.publish(user)
    return course


if __name__ == "__main__":
    import secrets
    from pathlib import Path

    path = Path(".sandbox/admin.txt")
    password = secrets.token_urlsafe(36)
    path.touch(mode=0o600, exist_ok=False)
    path.write_text(f"editor\n{password}\n")
    populate(get_user_model().objects.create_superuser("editor", "", password))
