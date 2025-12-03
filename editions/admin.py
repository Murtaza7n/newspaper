from django.contrib import admin, messages
from django.utils.html import format_html
from django.urls import path
from django.shortcuts import redirect, render
from django.db import transaction
from django.core.files.base import ContentFile
from .models import City, Article, ArticleInlineImage, Issue, Page, PageHotspot, Document, Video, Advertisement
from django import forms
from django.core.exceptions import ValidationError
from .forms import IssueUploadForm


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "seo_title", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("order", "name")
    fieldsets = (
        (None, {
            "fields": ("name", "slug", "image", "order"),
        }),
        ("SEO", {
            "classes": ("collapse",),
            "fields": ("seo_title", "seo_description", "seo_keywords"),
        }),
    )


class PageInline(admin.TabularInline):
    model = Page
    extra = 0
    fields = ("order", "image", "get_file_size", "compression_status")
    readonly_fields = ("get_file_size", "compression_status")
    
    def get_file_size(self, obj):
        if obj and obj.pk and obj.image and hasattr(obj.image, 'size') and obj.image.size:
            size_kb = obj.image.size / 1024
            if size_kb > 500:
                return format_html('<span style="color: #dc3545; font-weight: bold;">{:.1f} KB ⚠️</span>', size_kb)
            else:
                return format_html('<span style="color: #28a745; font-weight: bold;">{:.1f} KB ✅</span>', size_kb)
        return format_html('<span style="color: #666;">No file uploaded</span>')
    get_file_size.short_description = "File Size"
    
    def compression_status(self, obj):
        if obj and obj.pk and obj.image and hasattr(obj.image, 'size') and obj.image.size:
            size_kb = obj.image.size / 1024
            if size_kb > 500:
                return format_html('<span style="color: #dc3545; font-weight: bold;">❌ Over 500KB</span>')
            else:
                return format_html('<span style="color: #28a745; font-weight: bold;">✅ Compressed</span>')
        return format_html('<span style="color: #666;">Will compress on save</span>')
    compression_status.short_description = "Compression Status"


class PageHotspotInline(admin.TabularInline):
    model = PageHotspot
    extra = 0
    fields = ("title", "image", "x_pct", "y_pct", "w_pct", "h_pct", "link_url", "article")
    help_texts = {
        'image': 'Optional: upload a popup image. If X/Y/W/H are left empty, the whole box defaults to the uploaded image area.',
    }


class IssueAdminForm(forms.ModelForm):
    class Meta:
        model = Issue
        fields = ["is_global", "city", "date", "external_url"]

    def clean(self):
        cleaned = super().clean()
        is_global = cleaned.get("is_global")
        if is_global:
            # City is not required when global; force None
            cleaned["city"] = None
            # Enforce single global issue per date at app level (MySQL lacks partial unique constraints)
            issue_date = cleaned.get("date")
            if issue_date:
                qs = Issue.objects.filter(is_global=True, date=issue_date)
                if self.instance and self.instance.pk:
                    qs = qs.exclude(pk=self.instance.pk)
                if qs.exists():
                    raise ValidationError("There is already a global issue for this date. Edit that issue instead.")
        else:
            # Non-global requires a city
            if not cleaned.get("city"):
                raise ValidationError("Please select a city or mark the issue as global.")
        return cleaned


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    form = IssueAdminForm
    list_display = ("is_global", "city", "date", "seo_title", "created_at", "external_url")
    list_filter = ("is_global", "city", "date")
    date_hierarchy = "date"
    inlines = [PageInline]
    fieldsets = (
        (None, {
            "fields": ("is_global", "city", "date", "external_url"),
        }),
        ("SEO", {
            "classes": ("collapse",),
            "fields": ("seo_title", "seo_description", "seo_keywords"),
        }),
    )
    
    class Media:
        js = ('admin/issue_compression.js',)


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("issue", "order", "seo_title")
    list_filter = ("issue__city",)
    ordering = ("issue", "order")
    inlines = [PageHotspotInline]
    readonly_fields = ("image_preview",)
    fields = ("issue", "order", "image", "image_preview", "seo_title", "seo_description", "seo_keywords")

    class Media:
        css = {
            'all': ('admin/hotspots.css',)
        }
        js = ('admin/hotspots.js',)

    def image_preview(self, obj):
        if getattr(obj, 'image', None) and getattr(obj.image, 'url', None):
            return format_html('<img src="{}" style="max-width:100%; height:auto; display:block;" />', obj.image.url)
        return format_html('<div style="color:#666;">No image uploaded yet. Upload an image and save to see the preview here.</div>')
    image_preview.short_description = "Preview"


class ArticleInlineImageInline(admin.StackedInline):
    model = ArticleInlineImage
    extra = 0
    fields = ("image", "alt_text", "caption", "alignment", "use_original_size", "insert_at", "order")
    ordering = ("insert_at", "order")
    verbose_name = "Inline image"
    verbose_name_plural = "Inline images"


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "city", "slug", "seo_title", "created_at")
    list_filter = ("city", "is_global", "created_at")
    search_fields = ("title", "summary", "body", "meta_title", "meta_description")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ArticleInlineImageInline]
    fieldsets = (
        ("Article content", {
            "fields": ("is_global", "city", "title", "slug", "summary", "body"),
        }),
        ("Primary image", {
            "fields": ("image", "image_alt_text"),
        }),
        ("SEO", {
            "classes": ("collapse",),
            "fields": ("meta_title", "meta_description", "seo_title", "seo_description", "seo_keywords"),
        }),
    )


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("title", "city", "seo_title", "is_global", "is_featured", "created_at", "url_preview")
    list_filter = ("city", "is_global", "is_featured", "created_at")
    search_fields = ("title", "summary", "url")
    fields = ("is_global", "is_featured", "city", "title", "summary", "thumbnail", "url", "seo_title", "seo_description", "seo_keywords")
    readonly_fields = ("url_preview",)
    
    def url_preview(self, obj):
        if obj.url:
            return format_html('<a href="{}" target="_blank" style="color: #0b1934;">🔗 Open Video</a>', obj.url)
        return "No URL provided"
    url_preview.short_description = "Video Link"


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "seo_title", "uploaded_at")
    list_filter = ("city", "uploaded_at")
    search_fields = ("name",)
    fields = ("city", "name", "file", "seo_title", "seo_description", "seo_keywords")


@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ("title", "seo_title", "is_active", "order", "created_at", "image_preview")
    list_filter = ("is_active", "created_at")
    list_editable = ("is_active", "order")
    search_fields = ("title",)
    fields = ("title", "image", "link_url", "is_active", "order", "image_preview", "seo_title", "seo_description", "seo_keywords")
    
    class Media:
        css = {
            'all': ('admin/advertisement.css',)
        }
    readonly_fields = ("image_preview",)
    
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        # Add help text to the image field
        if 'image' in form.base_fields:
            form.base_fields['image'].help_text = "Upload JPG, PNG, GIF, or WebP images. GIF animations will play automatically in the ad rotation."
        return form
    ordering = ("order", "-created_at")
    
    def image_preview(self, obj):
        if getattr(obj, 'image', None) and getattr(obj.image, 'url', None):
            # Check if it's a GIF file
            is_gif = obj.image.name.lower().endswith('.gif') if obj.image.name else False
            gif_indicator = " 🎬" if is_gif else ""
            return format_html(
                '<img src="{}" style="max-width:200px; height:auto; display:block; border:1px solid #ddd; border-radius:4px;" />'
                '<div style="font-size:12px; color:#666; margin-top:4px;">{}</div>', 
                obj.image.url, 
                f"GIF Animation{gif_indicator}" if is_gif else "Static Image"
            )
        return format_html('<div style="color:#666;">No image uploaded yet. Upload an image and save to see the preview here.</div>')
    image_preview.short_description = "Ad Preview"


