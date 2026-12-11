from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from properties import views as property_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', property_views.listings, name='home'),
    path('properties/', include('properties.urls')),
    path('blog/', include('blog.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
