from cms.models.pluginmodel import CMSPlugin
from django.contrib.sites.models import Site
from django.core.validators import RegexValidator
from django.db import models

from .hosts import DEFAULT_HOST, HOST

MODES = [("live", "Live"), ("test", "Test")]
HELP = "Add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test."
TIMER_HELP = "Deadline timers need your shop’s own Plandalf host."
FRAMES = [
    ("modal", "Centred box"),
    ("slideout", "Panel from the side"),
    ("bottom", "Sheet from the bottom"),
    ("fullscreen", "Full screen"),
]
SIZES = [
    ("standard", "Standard"),
    ("compact", "Compact"),
    ("wide", "Wide"),
    ("fullscreen", "Full screen"),
]
POSITIONS = [
    ("inline", "In the page"),
    ("bar", "Floating bar"),
    ("banner", "Strip at the top of the page"),
]
ALIGN = [("left", "Left"), ("center", "Centre"), ("right", "Right")]


class PlandalfSettings(models.Model):
    site = models.OneToOneField(Site, on_delete=models.CASCADE)
    host = models.CharField(
        "Plandalf host",
        max_length=253,
        default=DEFAULT_HOST,
        validators=[
            RegexValidator(
                HOST,
                "Use a lowercase subdomain of plandalf.dev without a scheme, port or path.",
            )
        ],
        help_text=TIMER_HELP,
    )
    mode = models.CharField(
        "Default mode", max_length=4, choices=MODES, default="live", help_text=HELP
    )
    sitewide = models.BooleanField("Load on every page", default=False)

    class Meta:
        verbose_name = verbose_name_plural = "Plandalf settings"

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return str(self.site)


class Checkout(CMSPlugin):
    slug = models.SlugField("Checkout slug or link", max_length=255)
    mode = models.CharField(
        max_length=4, choices=[("", "Site default"), *MODES], blank=True, help_text=HELP
    )

    class Meta:
        abstract = True

    def __str__(self):
        return self.slug


class BuyButton(Checkout):
    label = models.CharField("Button text", max_length=200, default="Buy now")
    frame = models.CharField("Opens as", max_length=10, choices=FRAMES, default="modal")
    size = models.CharField(
        "Checkout size", max_length=10, choices=SIZES, default="standard"
    )
    timer = models.SlugField(
        "Deadline timer slug to apply", max_length=255, blank=True, help_text=TIMER_HELP
    )
    css_class = models.CharField(
        "CSS class", max_length=200, default="button", blank=True
    )
    alignment = models.CharField(max_length=6, choices=ALIGN, default="left")


class InlineCheckout(Checkout):
    pass


class DeadlineTimer(CMSPlugin):
    slug = models.SlugField("Deadline timer slug", max_length=255, help_text=TIMER_HELP)
    frame = models.CharField(
        "Shows as", max_length=6, choices=POSITIONS, default="inline"
    )

    def __str__(self):
        return self.slug
