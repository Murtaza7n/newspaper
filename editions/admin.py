from django.contrib import admin, messages
from django.urls import path
from django.shortcuts import redirect, render
from django.db import transaction
from django.core.files.base import ContentFile
from .models import City, Issue, Page, Document, Article
from .forms import IssueUploadForm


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
    change_list_template = "admin/editions/issue/change_list.html"

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path("upload/", self.admin_site.admin_view(self.upload_view), name="editions_issue_upload"),
        ]
        return custom + urls

    def upload_view(self, request):
        form = IssueUploadForm(request.POST or None, request.FILES or None)
        if request.method == "POST" and form.is_valid():
            city = form.cleaned_data["city"]
            issue_date = form.cleaned_data["date"]
            files = request.FILES.getlist("files")
            replace = form.cleaned_data.get("replace_existing", True)

            with transaction.atomic():
                issue, _ = Issue.objects.get_or_create(city=city, date=issue_date)
                if replace:
                    issue.pages.all().delete()

                if len(files) == 1 and (files[0].name or "").lower().endswith(".pdf"):
                    # Lazy import PyMuPDF to avoid startup dependency
                    import fitz  # type: ignore
                    doc = fitz.open(stream=files[0].read(), filetype="pdf")
                    for idx in range(doc.page_count):
                        p = doc.load_page(idx)
                        pix = p.get_pixmap(dpi=200)
                        image_bytes = pix.tobytes("png")
                        page_obj = Page(issue=issue, order=issue.pages.count() + 1)
                        page_obj.image.save(f"page_{page_obj.order}.png", ContentFile(image_bytes), save=True)
                else:
                    # Treat each upload as an image page
                    for f in files:
                        page_obj = Page(issue=issue, order=issue.pages.count() + 1)
                        page_obj.image.save(f.name, f, save=True)

            messages.success(request, "Issue uploaded successfully.")
            return redirect("..")

        context = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "form": form,
            "title": "Upload Newspaper Issue",
        }
        return render(request, "admin/editions/issue_upload.html", context)


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("issue", "order")
    list_filter = ("issue__city",)
    ordering = ("issue", "order")


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "uploaded_at")
    list_filter = ("city",)
    search_fields = ("name",)
    fields = ("city", "name", "file")


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "city", "created_at")
    list_filter = ("city",)
    search_fields = ("title", "summary", "body")
    fields = ("is_global", "city", "title", "summary", "body", "image")
