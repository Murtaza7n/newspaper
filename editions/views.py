from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.db import transaction
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from datetime import date
from .models import City, Issue, Page, Document, Article
from django.core.files.base import ContentFile


def homepage(request: HttpRequest) -> HttpResponse:
    cities = list(City.objects.order_by('name'))
    city_cards = []
    for c in cities:
        preview_url = None
        issue = Issue.objects.filter(city=c).order_by('-date').first()
        if issue:
            first_page = issue.pages.order_by('order').first()
            if first_page and first_page.image:
                preview_url = first_page.image.url
        # Fallback to city image only (avoid using document file as an image)
        if not preview_url and c.image:
            preview_url = c.image.url
        city_cards.append({ 'city': c, 'preview_url': preview_url })
    return render(request, 'homepage.html', { 'city_cards': city_cards })


def archive(request: HttpRequest) -> HttpResponse:
    cities = City.objects.order_by('name')
    city_slug = request.GET.get('city')
    selected_city = City.objects.filter(slug=city_slug).first() if city_slug else None
    month = request.GET.get('month')
    day = request.GET.get('day')
    issues = Issue.objects.all()
    if selected_city:
        issues = issues.filter(city=selected_city)
    if month:
        issues = issues.filter(date__month=month)
    if day:
        issues = issues.filter(date__day=day)
    issues = issues.order_by('-date')
    return render(request, 'archive.html', {
        'cities': cities,
        'selected_city': selected_city,
        'issues': issues,
    })


def upload_issue(request: HttpRequest) -> HttpResponse:
    cities = City.objects.order_by('name')
    if request.method == 'POST' and request.FILES.get('pdf'):
        # Import PyMuPDF lazily so the app can run without it unless uploading
        import fitz  # PyMuPDF
        city_id = request.POST.get('city_id')
        issue_date = request.POST.get('date')
        city = get_object_or_404(City, id=city_id)
        with transaction.atomic():
            issue, _ = Issue.objects.get_or_create(city=city, date=issue_date)
            # Clear existing pages if re-uploading
            issue.pages.all().delete()
            pdf_file = request.FILES['pdf']
            doc = fitz.open(stream=pdf_file.read(), filetype='pdf')
            for page_index in range(doc.page_count):
                page = doc.load_page(page_index)
                pix = page.get_pixmap(dpi=200)
                image_bytes = pix.tobytes('png')
                page_obj = Page(issue=issue, order=page_index + 1)
                page_obj.image.save(f"page_{page_index + 1}.png", ContentFile(image_bytes), save=True)
        return redirect(reverse('homepage') + f"?city={city.slug}")
    return render(request, 'upload.html', {
        'cities': cities,
        'today': date.today().isoformat(),
    })


def city_detail(request: HttpRequest, slug: str) -> HttpResponse:
    city = get_object_or_404(City, slug=slug)
    issue = Issue.objects.filter(city=city).order_by('-date').first()
    pages = list(issue.pages.all()) if issue else []
    top_articles = list(Article.objects.filter(Q(is_global=True) | Q(city=city)).order_by('-created_at')[:6])
    latest_document = Document.objects.filter(city=city).order_by('-uploaded_at').first()
    doc_is_pdf = False
    doc_is_image = False
    if latest_document:
        url_lower = latest_document.file.url.lower()
        doc_is_pdf = url_lower.endswith('.pdf')
        doc_is_image = any(url_lower.endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tif', '.tiff'])
    return render(request, 'city_detail.html', {
        'city': city,
        'issue': issue,
        'pages': pages,
        'top_articles': top_articles,
        'latest_document': latest_document,
        'doc_is_pdf': doc_is_pdf,
        'doc_is_image': doc_is_image,
    })


def article_detail(request: HttpRequest, slug: str) -> HttpResponse:
    article = get_object_or_404(Article, slug=slug)
    return render(request, 'article_detail.html', { 'article': article })
