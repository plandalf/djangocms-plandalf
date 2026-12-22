from django.contrib import admin

from .models import PlandalfSettings


@admin.register(PlandalfSettings)
class SettingsAdmin(admin.ModelAdmin):
    list_display = ("site", "host", "mode", "sitewide")
