from django.contrib import admin, messages
from django.urls import path
from django.shortcuts import redirect, render
from django.db import transaction
from django.core.files.base import ContentFile
from .models import City, Article, Issue, Page, PageHotspot
from .forms import IssueUploadForm


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


class PageInline(admin.TabularInline):
    model = Page
    extra = 0
    fields = ("order", "image")


class PageHotspotInline(admin.TabularInline):
    model = PageHotspot
    extra = 0
    fields = ("title", "x_pct", "y_pct", "w_pct", "h_pct", "article", "link_url")


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    list_display = ("city", "date", "created_at", "external_url")
    list_filter = ("city", "date")
    date_hierarchy = "date"
    inlines = [PageInline]


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("issue", "order")
    list_filter = ("issue__city",)
    ordering = ("issue", "order")
    inlines = [PageHotspotInline]

    class Media:
        css = {
            'all': ('admin/hotspots.css',)
        }
        js = ('admin/hotspots.js',)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "city", "created_at")
    list_filter = ("city",)
    search_fields = ("title", "summary", "body")
    fields = ("is_global", "city", "title", "summary", "body", "image")


