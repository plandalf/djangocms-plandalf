from urllib.parse import urlsplit

from cms.plugin_base import CMSPluginBase
from cms.plugin_pool import plugin_pool
from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import validate_slug
from django.templatetags.static import static

from . import models as m
from .rendering import configuration, editing


class CheckoutForm(forms.ModelForm):
    slug = forms.CharField(
        label="Checkout slug or link",
        max_length=2048,
        widget=forms.TextInput(attrs={"class": "vTextField"}),
    )

    def clean_slug(self):
        value = self.cleaned_data["slug"]
        if value.startswith(("https://", "http://")):
            try:
                link = urlsplit(value)
                if link.hostname:
                    value = link.path.rstrip("/").split("/")[-1]
            except ValueError:
                raise ValidationError("Enter a Checkout slug or link.")
        validate_slug(value)
        return value


def valid(value):
    try:
        validate_slug(value)
    except ValidationError:
        return False
    return bool(value)


class Element(CMSPluginBase):
    module = "Plandalf"
    text_enabled = True
    text_editor_preview = False
    render_template = "djangocms_plandalf/element.html"

    def icon_src(self, instance):
        return static("djangocms_plandalf/icon.png")

    def icon_alt(self, instance):
        return f"{self.name}: {instance.slug}"

    def render(self, context, instance, placeholder):
        request = context["request"]
        data = {"item": instance}
        if editing(request):
            data["editor_label"] = self.name
        elif valid(instance.slug) and (settings := configuration(request)):
            data.update(
                host=settings.host,
                kind=self.kind,
                mode=instance.mode
                if getattr(instance, "mode", None) in dict(m.MODES)
                else settings.mode,
            )
            if self.kind == "button":
                data.update(
                    frame=instance.frame
                    if instance.frame in dict(m.FRAMES)
                    else "modal",
                    size=instance.size
                    if instance.size in dict(m.SIZES)
                    else "standard",
                    alignment=instance.alignment
                    if instance.alignment in dict(m.ALIGN)
                    else "left",
                    timer=instance.timer if valid(instance.timer) else "",
                )
            elif self.kind == "timer":
                data["frame"] = (
                    instance.frame if instance.frame in dict(m.POSITIONS) else "inline"
                )
        context["pd"] = data
        return context


@plugin_pool.register_plugin
class PlandalfButton(Element):
    name = "Buy button · Open a Checkout on click"
    kind = "button"
    model = m.BuyButton
    form = CheckoutForm
    fields = (
        "slug",
        "label",
        "frame",
        "size",
        "timer",
        "css_class",
        "alignment",
        "mode",
    )


@plugin_pool.register_plugin
class PlandalfCheckout(Element):
    name = "Checkout on the page · Show the Checkout in place"
    kind = "checkout"
    model = m.InlineCheckout
    form = CheckoutForm
    fields = ("slug", "mode")


@plugin_pool.register_plugin
class PlandalfTimer(Element):
    name = "Deadline timer · Count down to a deadline"
    kind = "timer"
    model = m.DeadlineTimer
    fields = ("slug", "frame")
