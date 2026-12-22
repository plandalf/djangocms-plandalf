from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase

from .demo import populate


class Checks(TestCase):
    def setUp(self):
        cache.clear()
        self.user = get_user_model().objects.create_superuser("editor")
        self.course = populate(self.user)

    def test_public(self):
        for url in ("/aperture/", "/plain/"):
            response = self.client.get(url)
            self.assertContains(
                response, "/js/plandalf-sdk.js", count=int(url == "/aperture/")
            )

    def test_editor(self):
        from cms.toolbar.utils import (
            get_object_edit_url,
            get_object_preview_url,
            get_object_structure_url,
        )

        draft = self.course.copy(self.user)
        self.client.force_login(self.user)
        for route in (
            get_object_edit_url,
            get_object_preview_url,
            get_object_structure_url,
        ):
            r = self.client.get(route(draft.content))
            self.assertContains(
                r, "plandalf-sdk.js", count=int(route == get_object_preview_url)
            )
            if route == get_object_preview_url:
                self.assertContains(r, "Join for $249")
                self.assertContains(r, 'data-plandalf-size="compact"')
            else:
                self.assertNotContains(r, "data-plandalf-")
                for name in ("Buy button", "Checkout on the page", "Deadline timer"):
                    self.assertContains(r, name)
            self.assertEqual(r.status_code, 200)

    def test_text(self):
        from cms.api import add_plugin
        from djangocms_text.utils import plugin_to_tag

        from .demo import page

        version, slot = page(self.user, "Text", "text")
        text = add_plugin(slot, "TextPlugin", "en", body="")
        child = add_plugin(
            slot,
            "PlandalfButton",
            "en",
            target=text,
            position="last-child",
            slug="inside",
        )
        text.body = "<p>Hello " + plugin_to_tag(child) + "</p>"
        text.save()
        version.publish(self.user)
        r = self.client.get("/text/")
        self.assertContains(r, 'data-plandalf-present="inside"')
        self.assertContains(r, "plandalf-sdk.js", count=1)

    def test_cache(self):
        from unittest.mock import patch

        from cms.cache import invalidate_cms_page_cache
        from cms.cache.page import get_page_cache

        r = self.client.get("/aperture/")
        self.assertTrue(get_page_cache(r.wsgi_request))
        self.assertEqual(r.content, self.client.get("/aperture/").content)
        invalidate_cms_page_cache()
        with patch(
            "djangocms_plandalf.cms_plugins.Element.render",
            side_effect=AssertionError("placeholder miss"),
        ):
            self.assertEqual(r.content, self.client.get("/aperture/").content)

    def test_sitewide(self):
        from djangocms_plandalf.models import PlandalfSettings

        PlandalfSettings.objects.update(sitewide=True)
        for url in ("/aperture/", "/plain/"):
            self.assertContains(self.client.get(url), "plandalf-sdk.js", count=1)

    def test_sites(self):
        from cms.api import add_plugin
        from django.contrib.sites.models import Site

        from djangocms_plandalf.models import PlandalfSettings

        from .demo import HOST, page

        other = Site.objects.create(domain="second.example", name="second")
        with self.settings(SITE_ID=other.pk):
            PlandalfSettings.objects.create(
                site=other, host="second.plandalf.dev", mode="test"
            )
            version, slot = page(self.user, "Other", "aperture")
            add_plugin(slot, "PlandalfCheckout", "en", slug="second")
            version.publish(self.user)
            r = self.client.get("/aperture/")
            self.assertContains(r, "second.plandalf.dev")
            self.assertContains(r, 'data-plandalf-mode="test"')
        r = self.client.get("/aperture/")
        self.assertContains(r, HOST)
        self.assertNotContains(r, "second.plandalf.dev")

    def test_host(self):
        from django.core.exceptions import ValidationError

        from djangocms_plandalf.models import PlandalfSettings

        settings = PlandalfSettings.objects.get()
        for value in (
            "plandalf.dev",
            "x.plandalf.dev.evil",
            "x.plandalf.dev:443",
            "x.plandalf.dev\n",
            "-bad.plandalf.dev",
            '"><script>',
        ):
            settings.host = value
            with self.assertRaises(ValidationError):
                settings.save()
        PlandalfSettings.objects.update(host=value, sitewide=True)
        for url in ("/aperture/", "/plain/"):
            r = self.client.get(url)
            self.assertNotContains(r, "<script>")
            self.assertNotContains(r, "plandalf-sdk.js")

    def test_inputs(self):
        from djangocms_plandalf.models import BuyButton, InlineCheckout

        BuyButton.objects.update(
            label='<img src=x onerror="bad">', css_class='foo" onclick="bad'
        )
        InlineCheckout.objects.update(slug='"><script>')
        r = self.client.get("/aperture/")
        self.assertContains(r, "&lt;img")
        self.assertNotContains(r, "<img")
        self.assertNotContains(r, 'onclick="')
        self.assertNotContains(r, "data-plandalf-mount")

    def test_forms(self):
        from cms.plugin_pool import plugin_pool
        from django.contrib import admin
        from django.test import RequestFactory

        from djangocms_plandalf.models import HELP

        request = RequestFactory().get("/")
        request.user = self.user
        for kind in ("Button", "Checkout", "Timer"):
            cls = plugin_pool.get_plugin("Plandalf" + kind)
            form = cls(cls.model, admin.site).get_form(request)
            self.assertEqual(next(iter(form.base_fields)), "slug")
            if kind != "Timer":
                self.assertEqual(form.base_fields["mode"].help_text, HELP)
                obj = form({"slug": "https://demo.plandalf.dev/o/link-1/?x=2#here"})
                obj.is_valid()
                self.assertEqual(obj.cleaned_data["slug"], "link-1")
            self.assertIn("slug", form({"slug": "bad<script>"}).errors)

    def test_admin(self):
        from django.test import Client

        url = "/admin/djangocms_plandalf/plandalfsettings/add/"
        self.assertEqual(self.client.get(url).status_code, 302)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertContains(client.get(url), "Test domains")
        self.assertEqual(client.post(url, {}).status_code, 403)

    def test_policy(self):
        from djangocms_plandalf.csp import sources

        from .demo import HOST

        origin = "https://" + HOST
        stripe = ["https://js.stripe.com", "https://*.js.stripe.com"]
        paypal = "https://*.paypal.com"
        assets = "https://*.paypalobjects.com"
        fonts = "https://fonts.googleapis.com"
        static = "https://fonts.gstatic.com"
        self.assertEqual(
            sources(HOST),
            {
                "script-src-elem": [origin, *stripe, paypal, assets],
                "frame-src": [origin, *stripe, "https://hooks.stripe.com", paypal],
                "connect-src": [
                    origin,
                    "https://countdown.plandalf.dev",
                    "https://api.stripe.com",
                    paypal,
                    fonts,
                    static,
                ],
                "style-src-elem": ["'unsafe-inline'", fonts],
                "font-src": ["data:", static],
                "img-src": [
                    "data:",
                    origin,
                    "https://plandalf.dev",
                    "https://*.r2.cloudflarestorage.com",
                    assets,
                ],
            },
        )

    def test_copy_and_publish(self):
        from djangocms_plandalf.models import BuyButton, DeadlineTimer, InlineCheckout

        copy = self.course.copy(self.user)
        for model in (BuyButton, InlineCheckout, DeadlineTimer):
            fields = [
                field.name
                for field in model._meta.local_fields
                if not field.primary_key
            ]
            original, duplicate = model.objects.order_by("pk").values(*fields)
            self.assertEqual(original, duplicate)
        copy.publish(self.user)
        r = self.client.get("/aperture/")
        self.assertContains(r, "Join for $249")
        self.assertContains(r, "plandalf-sdk.js", count=1)
