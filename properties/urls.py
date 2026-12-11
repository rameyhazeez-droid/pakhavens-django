
from django.urls import path
from . import views

app_name = 'properties'

urlpatterns = [
    path('', views.listings, name='listings'),
    path('search/', views.search, name='search'),
    path('property/<slug:slug>/', views.property_detail, name='property_detail'),
    path('book/<slug:slug>/', views.inquiry_checkout, name='inquiry_checkout'),
    path('payment/jazzcash/<str:tracking_id>/', views.redirect_jazzcash, name='redirect_jazzcash'),
    path('payment/status/', views.payment_status, name='payment_status'),
    path('tracker/', views.tracker, name='tracker'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('policy/', views.policy, name='policy'),
]
