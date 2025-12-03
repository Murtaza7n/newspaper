from django.db import models
from django.db.models import Q
from django.utils.text import slugify
from django.core.validators import FileExtensionValidator
from io import BytesIO
from PIL import Image
from django.core.files.base import ContentFile


class City(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    image = models.ImageField(upload_to='cities/', blank=True, null=True)
    # SEO fields
    seo_title = models.CharField(max_length=255, blank=True, null=True, help_text="Optional SEO title (meta title)")
    seo_description = models.TextField(blank=True, null=True, help_text="Optional SEO description")
    seo_keywords = models.CharField(max_length=255, blank=True, null=True, help_text="Comma-separated SEO keywords")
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
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='issues', null=True, blank=True)
    date = models.DateField()
    # SEO fields
    seo_title = models.CharField(max_length=255, blank=True, null=True, help_text="Optional SEO title (meta title)")
    seo_description = models.TextField(blank=True, null=True, help_text="Optional SEO description")
    seo_keywords = models.CharField(max_length=255, blank=True, null=True, help_text="Comma-separated SEO keywords")
    is_global = models.BooleanField(default=False, help_text="If enabled, this issue's pages appear for all cities")
    created_at = models.DateTimeField(auto_now_add=True)
    external_url = models.URLField(blank=True, null=True, help_text="Optional link to full ePaper or external site")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['date'], condition=Q(is_global=True), name='unique_global_issue_per_date'),
            models.UniqueConstraint(fields=['city', 'date'], condition=Q(is_global=False), name='unique_city_issue_per_date'),
        ]
        ordering = ['-date', '-id']

    def __str__(self) -> str:
        city_name = self.city.name if getattr(self, 'city', None) else 'Global'
        return f"{city_name} - {self.date.isoformat()}"


def page_image_upload_to(instance: 'Page', filename: str) -> str:
    issue = instance.issue
    # Support global issues without a city
    city_slug = getattr(getattr(issue, 'city', None), 'slug', None) or 'global'
    issue_date = issue.date.isoformat() if getattr(issue, 'date', None) else 'unknown-date'
    order = instance.order if getattr(instance, 'order', None) else 1
    return f"issues/{city_slug}/{issue_date}/pages/{order:03d}_{filename}"


class Page(models.Model):
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='pages')
    order = models.PositiveIntegerField()
    image = models.ImageField(upload_to=page_image_upload_to)
    # SEO fields
    seo_title = models.CharField(max_length=255, blank=True, null=True, help_text="Optional SEO title (meta title)")
    seo_description = models.TextField(blank=True, null=True, help_text="Optional SEO description")
    seo_keywords = models.CharField(max_length=255, blank=True, null=True, help_text="Comma-separated SEO keywords")

    class Meta:
        unique_together = ('issue', 'order')
        ordering = ['order']

    def __str__(self) -> str:
        return f"{self.issue} - Page {self.order}"

    def save(self, *args, **kwargs):
        # Pre-save compression - only if image is uploaded and > 500KB
        if self.image and hasattr(self.image, 'size') and self.image.size and self.image.size > 500 * 1024:
            try:
                # Read the uploaded file data
                if hasattr(self.image, 'read'):
                    self.image.seek(0)  # Reset file pointer
                    data = self.image.read()
                    self.image.seek(0)  # Reset for Django to read again
                    
                    if data and len(data) > 500 * 1024:
                        reduced = self._compress_bytes_to_target_kb(data, 500)
                        if reduced and len(reduced) < len(data):
                            # Create new filename with .jpg extension
                            base_name = self.image.name.rsplit('.', 1)[0] if '.' in self.image.name else self.image.name
                            new_name = f"{base_name}.jpg"
                            # Replace the file content
                            self.image.file = ContentFile(reduced)
                            self.image.name = new_name
            except Exception as e:
                # Log error but don't break the save process
                print(f"Image compression failed: {e}")
        super().save(*args, **kwargs)

    def _compress_image_to_target_kb(self, target_kb: int) -> None:
        if not self.image:
            return
        # Load existing image from storage
        self.image.open('rb')
        try:
            img = Image.open(self.image)
        finally:
            self.image.close()

        # Always work in RGB for JPEG
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')

        target_bytes = target_kb * 1024

        # Helper to encode with a given quality
        def encode(jpeg_quality: int, source_img: Image.Image) -> bytes:
            buf = BytesIO()
            source_img.save(buf, format='JPEG', quality=jpeg_quality, optimize=True, progressive=True)
            return buf.getvalue()

        # Try qualities first without resizing
        for q in (85, 75, 65, 55, 45, 40):
            data = encode(q, img)
            if len(data) <= target_bytes:
                self._replace_image_with_bytes(data)
                return

        # If still too big, downscale in steps until under target or we hit a minimum size
        max_side = max(img.width, img.height)
        min_side_limit = 700  # don't go below ~700px on the long edge
        scale = 0.9
        work_img = img
        while max(work_img.width, work_img.height) > min_side_limit:
            new_w = int(work_img.width * scale)
            new_h = int(work_img.height * scale)
            if new_w < 1 or new_h < 1:
                break
            work_img = work_img.resize((new_w, new_h), Image.LANCZOS)
            for q in (85, 75, 65, 55, 45, 40):
                data = encode(q, work_img)
                if len(data) <= target_bytes:
                    self._replace_image_with_bytes(data)
                    return

        # Last resort: save the smallest we achieved if it's smaller than current
        smallest = encode(40, work_img)
        current_size = getattr(self.image, 'size', None)
        if current_size is None or len(smallest) < current_size:
            self._replace_image_with_bytes(smallest)

    def _replace_image_with_bytes(self, data: bytes) -> None:
        base_name = self.image.name.rsplit('.', 1)[0]
        new_name = f"{base_name}.jpg"
        self.image.save(new_name, ContentFile(data), save=False)
        super().save(update_fields=['image'])

    def _compress_bytes_to_target_kb(self, data: bytes, target_kb: int) -> bytes | None:
        try:
            img = Image.open(BytesIO(data))
        except Exception:
            return None
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        target_bytes = target_kb * 1024

        def encode(q: int, im: Image.Image) -> bytes:
            buf = BytesIO()
            im.save(buf, format='JPEG', quality=q, optimize=True, progressive=True)
            return buf.getvalue()

        for q in (85, 75, 65, 55, 45, 40):
            out = encode(q, img)
            if len(out) <= target_bytes:
                return out

        work = img
        min_side = 700
        while max(work.width, work.height) > min_side:
            new_w = int(work.width * 0.9)
            new_h = int(work.height * 0.9)
            if new_w < 1 or new_h < 1:
                break
            work = work.resize((new_w, new_h), Image.LANCZOS)
            for q in (85, 75, 65, 55, 45, 40):
                out = encode(q, work)
                if len(out) <= target_bytes:
                    return out

        smallest = encode(40, work)
        return smallest if len(smallest) < len(data) else None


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
    # SEO fields
    seo_title = models.CharField(max_length=255, blank=True, null=True, help_text="Optional SEO title (meta title)")
    seo_description = models.TextField(blank=True, null=True, help_text="Optional SEO description")
    seo_keywords = models.CharField(max_length=255, blank=True, null=True, help_text="Comma-separated SEO keywords")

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
    image_alt_text = models.CharField(max_length=255, blank=True, help_text="Custom ALT text for accessibility and SEO")
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    meta_title = models.CharField(max_length=255, blank=True, help_text="Overrides the default page title for this article")
    meta_description = models.TextField(blank=True, help_text="Custom description used in SEO and social previews")
    # Additional SEO fields
    seo_title = models.CharField(max_length=255, blank=True, null=True, help_text="Optional SEO title (meta title)")
    seo_description = models.TextField(blank=True, null=True, help_text="Optional SEO description")
    seo_keywords = models.CharField(max_length=255, blank=True, null=True, help_text="Comma-separated SEO keywords")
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


class ArticleInlineImage(models.Model):
    ALIGNMENT_CHOICES = [
        ("center", "Centered"),
        ("full", "Full width"),
        ("left", "Float left"),
        ("right", "Float right"),
    ]

    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='inline_images')
    image = models.ImageField(upload_to='articles/inline/')
    alt_text = models.CharField(max_length=255, blank=True, help_text="ALT text that describes the inline image")
    caption = models.CharField(max_length=255, blank=True)
    insert_at = models.PositiveIntegerField(
        default=0,
        help_text="Paragraph index after which this image should appear (0 = before the first paragraph).",
    )
    order = models.PositiveIntegerField(default=0, help_text="Ordering for images within the same paragraph slot.")
    alignment = models.CharField(max_length=12, choices=ALIGNMENT_CHOICES, default="center")
    use_original_size = models.BooleanField(
        default=True,
        help_text="Keep the uploaded width on desktop (while remaining responsive on smaller screens).",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['insert_at', 'order', 'id']
        verbose_name = "Inline image"
        verbose_name_plural = "Inline images"

    def __str__(self) -> str:
        base = self.alt_text or self.caption or self.image.name
        return f"{self.article.title} – {base}"


class Video(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='videos', blank=True, null=True)
    title = models.CharField(max_length=200)
    summary = models.TextField(blank=True)
    thumbnail = models.ImageField(upload_to='videos/', blank=True, null=True)
    url = models.URLField(help_text="YouTube video or channel URL")
    # SEO fields
    seo_title = models.CharField(max_length=255, blank=True, null=True, help_text="Optional SEO title (meta title)")
    seo_description = models.TextField(blank=True, null=True, help_text="Optional SEO description")
    seo_keywords = models.CharField(max_length=255, blank=True, null=True, help_text="Comma-separated SEO keywords")
    is_global = models.BooleanField(default=False, help_text="Show on all city pages")
    is_featured = models.BooleanField(default=False, help_text="Show in featured section")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.title


class Advertisement(models.Model):
    """Advertisement model for rotating ads on the website"""
    title = models.CharField(max_length=200, help_text="Ad title for admin reference")
    image = models.ImageField(upload_to='advertisements/', help_text="Advertisement image (JPG, PNG, GIF, WebP supported)")
    link_url = models.URLField(blank=True, help_text="Optional link when ad is clicked")
    is_active = models.BooleanField(default=True, help_text="Show this advertisement")
    # SEO fields
    seo_title = models.CharField(max_length=255, blank=True, null=True, help_text="Optional SEO title (meta title)")
    seo_description = models.TextField(blank=True, null=True, help_text="Optional SEO description")
    seo_keywords = models.CharField(max_length=255, blank=True, null=True, help_text="Comma-separated SEO keywords")
    order = models.PositiveIntegerField(default=0, help_text="Display order (0 = first)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self) -> str:
        return f"{self.title} ({'Active' if self.is_active else 'Inactive'})"