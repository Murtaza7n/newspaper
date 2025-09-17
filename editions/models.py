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