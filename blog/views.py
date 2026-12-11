from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Blogpost


def index(request):
    return render(request, 'index.html')


def blog_home(request):
    posts = Blogpost.objects.filter(is_published=True).order_by('-id')

    category = request.GET.get('category', '').strip()
    city = request.GET.get('city', '').strip()

    if category:
        posts = posts.filter(category=category)
    if city:
        posts = posts.filter(Q(title__icontains=city) | Q(category__icontains=city))

    context = {
        'posts': posts,
        'selected_category': category,
        'selected_city': city,
    }
    return render(request, 'blog/base.html', context)


def blog_detail(request, slug):
    post = get_object_or_404(Blogpost, slug=slug, is_published=True)
    recent_posts = Blogpost.objects.filter(is_published=True).exclude(id=post.id)[:4]

    context = {
        'post': post,
        'recent_posts': recent_posts,
    }
    return render(request, 'blog/blog_detail.html', context)
