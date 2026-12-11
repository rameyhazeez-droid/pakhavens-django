from django.contrib import admin
from .models import Blogpost


@admin.register(Blogpost)
class BlogpostAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'is_published', 'pub_date')
    list_filter = ('category', 'is_published', 'pub_date')
    search_fields = ('title', 'summary', 'content')
    prepopulated_fields = {'slug': ('title',)}
