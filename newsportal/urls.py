"""
URL configuration for newsportal project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from editions import views as ed_views
from newsportal import views as core_views

# Custom error handlers (defined in newsportal.views)
handler400 = 'newsportal.views.error_400'
handler403 = 'newsportal.views.error_403'
handler404 = 'newsportal.views.error_404'
handler500 = 'newsportal.views.error_500'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', ed_views.homepage, name='homepage'),
    # Archive and Upload kept for admin use; not linked on public UI
    path('archive/', ed_views.archive, name='archive'),
    path('upload/', ed_views.upload_issue, name='upload_issue'),
    path('about/', core_views.about, name='about'),
    path('contact/', core_views.contact, name='contact'),
    path('city/<slug:slug>/', ed_views.city_detail, name='city_detail'),
    path('article/<slug:slug>/', ed_views.article_detail, name='article_detail'),
    path('epaper/<slug:city_slug>/<int:year>/<int:month>/<int:day>/<int:order>/', ed_views.epaper_page, name='epaper_page'),
    path('videos/', ed_views.videos, name='videos'),
    path('articles/', ed_views.articles, name='articles'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
