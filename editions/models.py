from django.db import models
from django.utils.text import slugify
from django.core.validators import FileExtensionValidator


class City(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    image = models.ImageField(upload_to='cities/', blank=True, null=True)
    order = models.PositiveIntegerField(default=0, help_text="Order for display on homepage (0 = first)")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self) -> str:
        return self.name


class Issue(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='issues')
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    external_url = models.URLField(blank=True, null=True, help_text="Optional link to full ePaper or external site")

    class Meta:
        unique_together = ('city', 'date')
        ordering = ['-date', '-id']

    def __str__(self) -> str:
        return f"{self.city.name} - {self.date.isoformat()}"


def page_image_upload_to(instance: 'Page', filename: str) -> str:
    return f"issues/{instance.issue.city.slug}/{instance.issue.date.isoformat()}/pages/{instance.order:03d}_{filename}"


class Page(models.Model):
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='pages')
    order = models.PositiveIntegerField()
    image = models.ImageField(upload_to=page_image_upload_to)

    class Meta:
        unique_together = ('issue', 'order')
        ordering = ['order']

    def __str__(self) -> str:
        return f"{self.issue} - Page {self.order}"


class PageHotspot(models.Model):
    """Clickable region on a newspaper Page image that links to details."""
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name='hotspots')
    title = models.CharField(max_length=200, blank=True)
    # Coordinates are optional; if omitted, hotspot won't be clickable until set via drag
    x_pct = models.FloatField(help_text="Left position as % of image width (0-100)", blank=True, null=True)
    y_pct = models.FloatField(help_text="Top position as % of image height (0-100)", blank=True, null=True)
    w_pct = models.FloatField(help_text="Width as % of image width (0-100)", blank=True, null=True)
    h_pct = models.FloatField(help_text="Height as % of image height (0-100)", blank=True, null=True)
    # Optional: either upload an image or link to an article/URL
    image = models.ImageField(upload_to='hotspots/', blank=True, null=True)
    article = models.ForeignKey('Article', on_delete=models.SET_NULL, blank=True, null=True)
    link_url = models.URLField(blank=True, help_text="If set, overrides article link")

    class Meta:
        ordering = ['page', 'id']

    def __str__(self) -> str:
        return self.title or f"Hotspot on {self.page}"

    def get_target_url(self) -> str:
        # Prefer explicit link if provided
        if self.link_url:
            return self.link_url
        if self.article:
            return f"/article/{self.article.slug}/"
        return "#"

    def clean(self):
        # Clamp values to 0..100 if provided
        def clamp(value):
            if value is None:
                return None
            try:
                v = float(value)
            except (TypeError, ValueError):
                return None
            if v < 0:
                v = 0
            if v > 100:
                v = 100
            return v
        self.x_pct = clamp(self.x_pct)
        self.y_pct = clamp(self.y_pct)
        self.w_pct = clamp(self.w_pct)
        self.h_pct = clamp(self.h_pct)


class Document(models.Model):
    """Generic uploaded document for a newspaper file of any extension, tied to a city."""
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='documents')
    name = models.CharField(max_length=200)
    file = models.FileField(upload_to='documents/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


def document_page_image_upload_to(instance, filename: str) -> str:
    # Temporary stub kept for backward migration compatibility
    try:
        city_slug = getattr(getattr(instance, 'document', None), 'city', None).slug
        doc_id = getattr(getattr(instance, 'document', None), 'id', None)
        order = getattr(instance, 'order', 1)
        if city_slug and doc_id:
            return f"documents/{city_slug}/{doc_id}/pages/{order:03d}_{filename}"
    except Exception:
        pass
    return f"documents/pages/{filename}"

class Article(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='articles', blank=True, null=True)
    title = models.CharField(max_length=200)
    summary = models.TextField(blank=True)
    body = models.TextField()
    image = models.ImageField(upload_to='articles/', blank=True, null=True)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    is_global = models.BooleanField(default=False, help_text="Show this article on all city pages")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            city_part = self.city.slug if self.city else 'all-cities'
            base = slugify(f"{city_part}-{self.title}")[:220]
            slug_candidate = base
            counter = 2
            # Ensure slug uniqueness without relying on DB errors
            from django.db.models import Q  # local import to avoid cycles
            while Article.objects.filter(Q(slug=slug_candidate)).exists():
                suffix = f"-{counter}"
                slug_candidate = f"{base[:220 - len(suffix)]}{suffix}"
                counter += 1
            self.slug = slug_candidate
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.title


class Video(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='videos', blank=True, null=True)
    title = models.CharField(max_length=200)
    summary = models.TextField(blank=True)
    thumbnail = models.ImageField(upload_to='videos/', blank=True, null=True)
    url = models.URLField(help_text="YouTube video or channel URL")
    is_global = models.BooleanField(default=False, help_text="Show on all city pages")
    is_featured = models.BooleanField(default=False, help_text="Show in featured section")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.title

