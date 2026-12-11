from django.db import models
from django.utils.text import slugify


class Blogpost(models.Model):
    CATEGORY_CHOICES = [
        ('market_trends', 'Market Trends'),
        ('society_guides', 'DHA & Bahria Updates'),
        ('construction', 'Construction & Material Rates'),
        ('investment', 'Investment & Tax Laws'),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='market_trends')
    author = models.CharField(max_length=100, default='PakHavens Editorial')
    summary = models.CharField(max_length=400)
    content = models.TextField()
    thumbnail = models.ImageField(upload_to='blog/images/', blank=True, null=True)
    is_published = models.BooleanField(default=True)
    pub_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-pub_date']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            self.slug = base_slug
            counter = 1
            while Blogpost.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{base_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
