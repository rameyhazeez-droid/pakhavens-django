from django.db import models
from django.utils.text import slugify
from cloudinary.models import CloudinaryField


class City(models.Model):
    name = models.CharField(max_length=100, unique=True)  # e.g., Lahore, Islamabad, Karachi, Bahawalpur
    slug = models.SlugField(max_length=120, unique=True, blank=True)

    class Meta:
        verbose_name_plural = 'Cities'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Society(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='societies')
    name = models.CharField(max_length=150)  # e.g., DHA Phase 6, Bahria Town, Model Town
    slug = models.SlugField(max_length=170, unique=True, blank=True)

    class Meta:
        verbose_name_plural = 'Societies'
        unique_together = ('city', 'name')
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.city.name}-{self.name}")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name}, {self.city.name}"


class Property(models.Model):
    PURPOSE_CHOICES = [
        ('sale', 'For Sale'),
        ('rent', 'For Rent'),
    ]
    PROPERTY_TYPE_CHOICES = [
        ('house', 'House'),
        ('plot', 'Residential Plot'),
        ('commercial', 'Commercial Plot / Shop'),
        ('apartment', 'Apartment / Flat'),
        ('farmhouse', 'Farmhouse'),
    ]
    AREA_UNIT_CHOICES = [
        ('marla', 'Marla'),
        ('kanal', 'Kanal'),
        ('sqft', 'Sq. Ft.'),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    city = models.ForeignKey(City, on_delete=models.PROTECT, related_name='properties')
    society = models.ForeignKey(Society, on_delete=models.SET_NULL, null=True, blank=True, related_name='properties')
    purpose = models.CharField(max_length=10, choices=PURPOSE_CHOICES, default='sale')
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE_CHOICES, default='house')
    price = models.DecimalField(max_digits=15, decimal_places=2, help_text="Price in PKR")
    area_size = models.DecimalField(max_digits=8, decimal_places=2)
    area_unit = models.CharField(max_length=10, choices=AREA_UNIT_CHOICES, default='marla')
    bedrooms = models.PositiveSmallIntegerField(default=0)
    bathrooms = models.PositiveSmallIntegerField(default=0)
    location_detail = models.CharField(max_length=255, blank=True, help_text="Block, Sector, or Street details")
    desc = models.CharField(max_length=1000)
    main_image = CloudinaryField('image', folder='properties/images', blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Properties'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            self.slug = base_slug
            counter = 1
            while Property.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{base_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.area_size} {self.get_area_unit_display()} - {self.city.name})"


class PropertyImage(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='gallery_images')
    image = CloudinaryField('image', folder='properties/images')
    caption = models.CharField(max_length=150, blank=True)

    def __str__(self):
        return f"Image for {self.property.title}"


class Inquiry(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Inquiry Received'),
        ('visit_scheduled', 'Site Visit Scheduled'),
        ('token_paid', 'Token Paid / Reserved'),
        ('completed', 'Deal Closed'),
        ('cancelled', 'Cancelled'),
    ]

    tracking_id = models.CharField(max_length=20, unique=True, blank=True)
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='inquiries')
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20, help_text="e.g., 03001234567")
    preferred_visit_date = models.DateField(null=True, blank=True)
    message = models.TextField(blank=True)
    token_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_paid = models.BooleanField(default=False)
    jazzcash_txn_ref = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Inquiries & Bookings'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.tracking_id:
            import uuid
            self.tracking_id = f"PKH-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.tracking_id} - {self.full_name} ({self.property.title})"


class SiteBanner(models.Model):
    title = models.CharField(max_length=150)
    subtitle = models.CharField(max_length=255, blank=True)
    image = CloudinaryField('image', folder='properties/images')
    link_url = models.CharField(max_length=255, blank=True, default='/properties/')
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title
