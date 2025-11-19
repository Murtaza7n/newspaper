import re
import calendar
from collections import defaultdict
from datetime import date
from typing import Dict, List

from django.conf import settings
from django.contrib import messages
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.utils.html import conditional_escape, format_html

from .models import City, Issue, Page, Document, Article, Video, Advertisement


def homepage(request: HttpRequest) -> HttpResponse:
    cities = list(City.objects.order_by('order', 'name'))
    city_cards = []
    for c in cities:
        preview_url = None
        # Prefer latest issue for the city
        issue = Issue.objects.filter(city=c).order_by('-date').first()
        if not issue:
            # Fallback to latest global issue if city has none
            issue = Issue.objects.filter(is_global=True).order_by('-date').first()
        if issue:
            first_page = issue.pages.order_by('order').first()
            if first_page and first_page.image:
                try:
                    if first_page.image.url:
                        preview_url = first_page.image.url
                except (ValueError, AttributeError):
                    preview_url = None
        # Fallback to city image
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
    month_choices = [(i, calendar.month_name[i]) for i in range(1, 13)]
    day_choices = list(range(1, 32))
    return render(request, 'archive.html', {
        'cities': cities,
        'selected_city': selected_city,
        'issues': issues,
        'month_choices': month_choices,
        'day_choices': day_choices,
        'current_month': month or '',
        'current_day': day or '',
        'current_city': city_slug or '',
    })


def upload_issue(request: HttpRequest) -> HttpResponse:
    cities = City.objects.order_by('name')
    if request.method == 'POST' and request.FILES.getlist('files'):
        city_id = request.POST.get('city_id')
        issue_date = request.POST.get('date')
        files = request.FILES.getlist('files')
        if not files:
            messages.error(request, "Please select at least one file to upload.")
            return redirect('upload_issue')
        city = get_object_or_404(City, id=city_id)
        with transaction.atomic():
            make_global = bool(request.POST.get('is_global'))
            # For global issues, create/find issue without binding to a city
            if make_global:
                issue, _ = Issue.objects.get_or_create(city=None, date=issue_date)
            else:
                issue, _ = Issue.objects.get_or_create(city=city, date=issue_date)
            issue.is_global = make_global
            issue.external_url = request.POST.get('external_url') or None
            issue.save()
            issue.pages.all().delete()
            # Single PDF path
            first_name = (files[0].name or '').lower()
            if len(files) == 1 and first_name.endswith('.pdf'):
                try:
                    import fitz  # PyMuPDF
                    pdf_file = files[0]
                    pdf_bytes = pdf_file.read()
                    if not pdf_bytes:
                        messages.error(request, "Uploaded PDF is empty.")
                        return redirect('upload_issue')
                    doc = fitz.open(stream=pdf_bytes, filetype='pdf')
                    for page_index in range(doc.page_count):
                        page = doc.load_page(page_index)
                        pix = page.get_pixmap(dpi=200)
                        image_bytes = pix.tobytes('png')
                        page_obj = Page(issue=issue, order=page_index + 1)
                        page_obj.image.save(f"page_{page_index + 1}.png", ContentFile(image_bytes), save=True)
                except Exception:
                    messages.error(request, "PDF processing failed on the server. Please upload page images instead of a PDF.")
                    return redirect('upload_issue')
            else:
                # Treat provided files as images; save in provided order
                try:
                    order = 1
                    max_pages = 50  # reasonable cap to prevent abuse
                    compression_success_count = 0
                    compression_fail_count = 0
                    
                    for f in files[:max_pages]:
                        if not getattr(f, 'name', None):
                            continue
                        if not any(f.name.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tif', '.tiff']):
                            continue
                        
                        page_obj = Page(issue=issue, order=order)
                        original_size = f.size if hasattr(f, 'size') else 0
                        
                        # Save the page - compression happens automatically in the model's save method
                        page_obj.image.save(f.name, f, save=True)
                        
                        # Check if compression was successful
                        if hasattr(page_obj.image, 'size') and page_obj.image.size:
                            final_size = page_obj.image.size
                            if original_size > 500 * 1024 and final_size <= 500 * 1024:
                                compression_success_count += 1
                            elif original_size > 500 * 1024 and final_size > 500 * 1024:
                                compression_fail_count += 1
                        
                        order += 1
                    
                    if order == 1:
                        messages.error(request, "No valid image files were provided.")
                        return redirect('upload_issue')
                    
                    # Provide feedback about compression
                    if compression_success_count > 0:
                        messages.success(request, f"Successfully compressed {compression_success_count} image(s) to under 500KB.")
                    if compression_fail_count > 0:
                        messages.warning(request, f"Warning: {compression_fail_count} image(s) could not be compressed to 500KB and may be large.")
                    
                except Exception as e:
                    messages.error(request, f"One or more images failed to upload: {str(e)}. Please verify the files and try again.")
                    return redirect('upload_issue')
        return redirect(reverse('homepage') + f"?city={city.slug}")
    return render(request, 'upload.html', {
        'cities': cities,
        'today': date.today().isoformat(),
    })


def city_detail(request: HttpRequest, slug: str) -> HttpResponse:
    city = get_object_or_404(City, slug=slug)
    issue = Issue.objects.filter(city=city).order_by('-date').first()
    # Fallback: show most recent global issue if city has none
    if not issue:
        issue = Issue.objects.filter(is_global=True).order_by('-date').first()
    pages = list(issue.pages.all()) if issue else []
    # For city page: show only the first page and a link to next
    first_page = None
    next_page = None
    prev_page = None
    preview_pages = []
    if issue:
        pages_sorted = list(issue.pages.order_by('order'))
        if pages_sorted:
            # Filter out pages without valid images
            valid_pages = []
            for page in pages_sorted:
                try:
                    if page.image and page.image.url:
                        valid_pages.append(page)
                except (ValueError, AttributeError):
                    # Skip pages with missing or corrupted images
                    continue
            
            if valid_pages:
                first_page = valid_pages[0]
                next_page = valid_pages[1] if len(valid_pages) > 1 else None
                prev_page = None  # on the city page we start from first; no previous
                preview_pages = valid_pages[1:4]  # show next 2-3 page thumbnails
    top_articles = list(
        Article.objects.filter(Q(is_global=True) | Q(city=city))
        .order_by('-created_at')[:4]
    )
    featured_articles = list(Article.objects.filter(Q(is_global=True) | Q(city=city)).order_by('-created_at')[:3])
    featured_videos = list(Video.objects.filter(Q(is_global=True) | Q(city=city), is_featured=True).order_by('-created_at')[:3])
    sidebar_videos = list(Video.objects.filter(Q(is_global=True) | Q(city=city)).order_by('-created_at')[:4])
    latest_document = Document.objects.filter(city=city).order_by('-uploaded_at').first()
    advertisements = list(Advertisement.objects.filter(is_active=True).order_by('order', '-created_at'))
    doc_pages = []
    doc_is_pdf = False
    doc_is_image = False
    if latest_document and latest_document.file:
        try:
            url_lower = latest_document.file.url.lower()
            doc_is_pdf = url_lower.endswith('.pdf')
            doc_is_image = any(url_lower.endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tif', '.tiff'])
        except (ValueError, AttributeError):
            # File doesn't exist or is corrupted
            latest_document = None
    return render(request, 'city_detail.html', {
        'city': city,
        'issue': issue,
        'pages': pages,
        'first_page': first_page,
        'next_page': next_page,
        'prev_page': prev_page,
        'preview_pages': preview_pages,
        'top_articles': top_articles,
        'featured_articles': featured_articles,
        'featured_videos': featured_videos,
        'sidebar_videos': sidebar_videos,
        'latest_document': latest_document,
        'doc_pages': doc_pages,
        'doc_is_pdf': doc_is_pdf,
        'doc_is_image': doc_is_image,
        'advertisements': advertisements,
    })


def _build_article_sections(article: Article) -> List[Dict[str, object]]:
    """Return ordered blocks of text and inline images for the article detail template."""
    inline_images = list(article.inline_images.all())
    image_slots: dict[int, list] = defaultdict(list)
    for img in inline_images:
        slot = max(img.insert_at, 0)
        image_slots[slot].append(img)

    raw_body = article.body or ""
    normalized = raw_body.replace('\r\n', '\n')
    paragraphs = [p.strip() for p in re.split(r'\n\s*\n', normalized) if p.strip()]

    sections: List[Dict[str, object]] = []

    def append_images(slot_index: int) -> None:
        for inline_image in image_slots.get(slot_index, []):
            sections.append({"type": "image", "image": inline_image})

    append_images(0)

    if paragraphs:
        for idx, paragraph in enumerate(paragraphs, start=1):
            paragraph_html = format_html("<p>{}</p>", conditional_escape(paragraph))
            sections.append({"type": "text", "html": paragraph_html})
            append_images(idx)
    elif raw_body.strip():
        paragraph_html = format_html("<p>{}</p>", conditional_escape(raw_body.strip()))
        sections.append({"type": "text", "html": paragraph_html})
        append_images(1)
    else:
        append_images(1)

    return sections


def article_detail(request: HttpRequest, slug: str) -> HttpResponse:
    article = get_object_or_404(Article.objects.prefetch_related('inline_images'), slug=slug)
    sections = _build_article_sections(article)
    page_title = article.meta_title.strip() if article.meta_title else f"{article.title} - Sanjh News"
    meta_description = article.meta_description.strip() if article.meta_description else (article.summary[:155] if article.summary else "")
    return render(request, 'article_detail.html', {
        'article': article,
        'article_sections': sections,
        'page_title': page_title,
        'meta_description': meta_description,
    })


def epaper_page(request: HttpRequest, city_slug: str, year: int, month: int, day: int, order: int) -> HttpResponse:
    city = get_object_or_404(City, slug=city_slug)
    # Allow global issue to be shown on any city route
    issue = Issue.objects.filter(city=city, date=date(year, month, day)).first()
    if not issue:
        issue = get_object_or_404(Issue, is_global=True, date=date(year, month, day))
    page = get_object_or_404(Page, issue=issue, order=order)
    
    # Check if the page has a valid image
    try:
        if not page.image or not page.image.url:
            raise ValueError("Page has no valid image")
    except (ValueError, AttributeError):
        # Redirect to city page if image is missing
        return redirect('city_detail', slug=city.slug)
    
    pages = list(issue.pages.order_by('order'))
    next_page = None
    prev_page = None
    for p in pages:
        if p.order == page.order + 1:
            try:
                if p.image and p.image.url:
                    next_page = p
                    break
            except (ValueError, AttributeError):
                continue
    for p in pages:
        if p.order == page.order - 1:
            try:
                if p.image and p.image.url:
                    prev_page = p
                    break
            except (ValueError, AttributeError):
                continue
    ctx = {
        'city': city,
        'issue': issue,
        'page': page,
        'next_page': next_page,
        'prev_page': prev_page,
    }
    return render(request, 'epaper_page.html', ctx)


def videos(request: HttpRequest) -> HttpResponse:
    """Public listing of videos with optional city filter. Shows global and city-specific videos."""
    cities = City.objects.order_by('order', 'name')
    city_slug = request.GET.get('city')
    selected_city = City.objects.filter(slug=city_slug).first() if city_slug else None

    if selected_city:
        videos_qs = Video.objects.filter(Q(is_global=True) | Q(city=selected_city)).order_by('-created_at')
    else:
        videos_qs = Video.objects.all().order_by('-created_at')

    return render(request, 'videos.html', {
        'cities': cities,
        'selected_city': selected_city,
        'videos': list(videos_qs),
    })


def articles(request: HttpRequest) -> HttpResponse:
    """Public listing of articles with optional city filter. Shows global and city-specific articles."""
    cities = City.objects.order_by('order', 'name')
    city_slug = request.GET.get('city')
    selected_city = City.objects.filter(slug=city_slug).first() if city_slug else None

    if selected_city:
        articles_qs = Article.objects.filter(Q(is_global=True) | Q(city=selected_city)).order_by('-created_at')
    else:
        articles_qs = Article.objects.all().order_by('-created_at')

    return render(request, 'articles.html', {
        'cities': cities,
        'selected_city': selected_city,
        'articles': list(articles_qs),
    })