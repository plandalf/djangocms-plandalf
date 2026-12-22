import re

import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("cms", "0041_alter_pageurl_unique_together_pageurl_site_and_more"),
        ("sites", "0002_alter_domain_unique"),
    ]

    operations = [
        migrations.CreateModel(
            name="BuyButton",
            fields=[
                (
                    "cmsplugin_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        related_name="%(app_label)s_%(class)s",
                        serialize=False,
                        to="cms.cmsplugin",
                    ),
                ),
                (
                    "slug",
                    models.SlugField(
                        max_length=255, verbose_name="Checkout slug or link"
                    ),
                ),
                (
                    "mode",
                    models.CharField(
                        blank=True,
                        choices=[
                            ("", "Site default"),
                            ("live", "Live"),
                            ("test", "Test"),
                        ],
                        help_text="Add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test.",
                        max_length=4,
                    ),
                ),
                (
                    "label",
                    models.CharField(
                        default="Buy now", max_length=200, verbose_name="Button text"
                    ),
                ),
                (
                    "frame",
                    models.CharField(
                        choices=[
                            ("modal", "Centred box"),
                            ("slideout", "Panel from the side"),
                            ("bottom", "Sheet from the bottom"),
                            ("fullscreen", "Full screen"),
                        ],
                        default="modal",
                        max_length=10,
                        verbose_name="Opens as",
                    ),
                ),
                (
                    "size",
                    models.CharField(
                        choices=[
                            ("standard", "Standard"),
                            ("compact", "Compact"),
                            ("wide", "Wide"),
                            ("fullscreen", "Full screen"),
                        ],
                        default="standard",
                        max_length=10,
                        verbose_name="Checkout size",
                    ),
                ),
                (
                    "timer",
                    models.SlugField(
                        blank=True,
                        help_text="Deadline timers need your shop’s own Plandalf host.",
                        max_length=255,
                        verbose_name="Deadline timer slug to apply",
                    ),
                ),
                (
                    "css_class",
                    models.CharField(
                        blank=True,
                        default="button",
                        max_length=200,
                        verbose_name="CSS class",
                    ),
                ),
                (
                    "alignment",
                    models.CharField(
                        choices=[
                            ("left", "Left"),
                            ("center", "Centre"),
                            ("right", "Right"),
                        ],
                        default="left",
                        max_length=6,
                    ),
                ),
            ],
            options={
                "abstract": False,
            },
            bases=("cms.cmsplugin",),
        ),
        migrations.CreateModel(
            name="DeadlineTimer",
            fields=[
                (
                    "cmsplugin_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        related_name="%(app_label)s_%(class)s",
                        serialize=False,
                        to="cms.cmsplugin",
                    ),
                ),
                (
                    "slug",
                    models.SlugField(
                        help_text="Deadline timers need your shop’s own Plandalf host.",
                        max_length=255,
                        verbose_name="Deadline timer slug",
                    ),
                ),
                (
                    "frame",
                    models.CharField(
                        choices=[
                            ("inline", "In the page"),
                            ("bar", "Floating bar"),
                            ("banner", "Strip at the top of the page"),
                        ],
                        default="inline",
                        max_length=6,
                        verbose_name="Shows as",
                    ),
                ),
            ],
            bases=("cms.cmsplugin",),
        ),
        migrations.CreateModel(
            name="InlineCheckout",
            fields=[
                (
                    "cmsplugin_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        related_name="%(app_label)s_%(class)s",
                        serialize=False,
                        to="cms.cmsplugin",
                    ),
                ),
                (
                    "slug",
                    models.SlugField(
                        max_length=255, verbose_name="Checkout slug or link"
                    ),
                ),
                (
                    "mode",
                    models.CharField(
                        blank=True,
                        choices=[
                            ("", "Site default"),
                            ("live", "Live"),
                            ("test", "Test"),
                        ],
                        help_text="Add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test.",
                        max_length=4,
                    ),
                ),
            ],
            options={
                "abstract": False,
            },
            bases=("cms.cmsplugin",),
        ),
        migrations.CreateModel(
            name="PlandalfSettings",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "host",
                    models.CharField(
                        default="admin.plandalf.dev",
                        help_text="Deadline timers need your shop’s own Plandalf host.",
                        max_length=253,
                        validators=[
                            django.core.validators.RegexValidator(
                                re.compile(
                                    "\\A(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\\.)+plandalf\\.dev\\Z"
                                ),
                                "Use a lowercase subdomain of plandalf.dev without a scheme, port or path.",
                            )
                        ],
                        verbose_name="Plandalf host",
                    ),
                ),
                (
                    "mode",
                    models.CharField(
                        choices=[("live", "Live"), ("test", "Test")],
                        default="live",
                        help_text="Add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test.",
                        max_length=4,
                        verbose_name="Default mode",
                    ),
                ),
                (
                    "sitewide",
                    models.BooleanField(
                        default=False, verbose_name="Load on every page"
                    ),
                ),
                (
                    "site",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE, to="sites.site"
                    ),
                ),
            ],
            options={
                "verbose_name": "Plandalf settings",
                "verbose_name_plural": "Plandalf settings",
            },
        ),
    ]
