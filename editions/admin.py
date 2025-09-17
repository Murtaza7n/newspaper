from django.contrib import admin
from .models import City, Issue, Page


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


class PageInline(admin.TabularInline):
    model = Page
    extra = 0
    fields = ("order", "image")


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    list_display = ("city", "date", "created_at")
    list_filter = ("city", "date")
    date_hierarchy = "date"
    inlines = [PageInline]


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("issue", "order")
    list_filter = ("issue__city",)
    ordering = ("issue", "order")
