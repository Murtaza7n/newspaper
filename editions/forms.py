from typing import List
from django import forms
from .models import City


ALLOWED_IMAGE_EXTENSIONS: List[str] = [
    ".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"
]


class MultiFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class IssueUploadForm(forms.Form):
    city = forms.ModelChoiceField(queryset=City.objects.all(), required=True)
    date = forms.DateField(required=True, widget=forms.DateInput(attrs={"type": "date"}))
    files = forms.FileField(
        required=True,
        widget=MultiFileInput(attrs={"multiple": True}),
        help_text="Upload a single PDF or one/more images (jpg, png, webp, bmp, tiff).",
    )
    replace_existing = forms.BooleanField(
        required=False,
        initial=True,
        help_text="If checked, replaces any existing pages for this issue.",
    )

    def clean(self):
        cleaned = super().clean()
        files = self.files.getlist("files") if hasattr(self, "files") else []
        if not files:
            raise forms.ValidationError("Please upload at least one file.")
        if len(files) > 1:
            # All must be images if multiple
            for f in files:
                name = (f.name or "").lower()
                if not any(name.endswith(ext) for ext in ALLOWED_IMAGE_EXTENSIONS):
                    raise forms.ValidationError("Multiple uploads must be images.")
        return cleaned


