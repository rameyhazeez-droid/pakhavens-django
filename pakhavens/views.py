from django.shortcuts import render


def index(request):
    return render(request, 'index.html')
from django.shortcuts import render
from properties.models import Property, City, SiteBanner
from blog.models import Blogpost


def index(request):
    featured_properties = Property.objects.filter(is_available=True, is_featured=True)[:6]
    if not featured_properties.exists():
        featured_properties = Property.objects.filter(is_available=True)[:6]
    banners = SiteBanner.objects.filter(is_active=True)
    cities = City.objects.all()
    latest_posts = Blogpost.objects.filter(is_published=True)[:3]

    context = {
        'featured_properties': featured_properties,
        'banners': banners,
        'cities': cities,
        'latest_posts': latest_posts,
    }
    return render(request, 'index.html', context)
