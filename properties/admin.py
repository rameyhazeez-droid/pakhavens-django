from django.contrib import admin
from .models import City, Society, Property, PropertyImage, Inquiry, SiteBanner


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 3


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Society)
class SocietyAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'slug')
    list_filter = ('city',)
    search_fields = ('name', 'city__name')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title', 'city', 'society', 'purpose', 'property_type', 'price', 'area_size', 'area_unit', 'is_featured', 'is_available')
    list_filter = ('purpose', 'property_type', 'city', 'is_featured', 'is_available')
    search_fields = ('title', 'location_detail', 'desc')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [PropertyImageInline]


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ('tracking_id', 'full_name', 'phone', 'property', 'status', 'token_amount', 'is_paid', 'created_at')
    list_filter = ('status', 'is_paid', 'created_at')
    search_fields = ('tracking_id', 'full_name', 'phone', 'email', 'jazzcash_txn_ref')
    readonly_fields = ('tracking_id', 'created_at')


@admin.register(SiteBanner)
class SiteBannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'order')
    list_editable = ('is_active', 'order')
