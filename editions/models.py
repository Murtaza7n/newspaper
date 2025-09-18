from django.db import models
from django.utils.text import slugify
from django.core.validators import FileExtensionValidator


class City(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    image = models.ImageField(upload_to='cities/', blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class Issue(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='issues')
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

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


class Document(models.Model):
    """Generic uploaded document for a newspaper file of any extension, tied to a city."""
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='documents')
    name = models.CharField(max_length=200)
    file = models.FileField(upload_to='documents/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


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