import re
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from .models import Property, City, Society, Inquiry, SiteBanner


def listings(request):
    all_properties = Property.objects.filter(is_available=True)
    cities = City.objects.all()
    banner = SiteBanner.objects.filter(is_active=True).order_by('order').first()
    purpose = request.GET.get('purpose')
    if purpose in ['sale', 'rent']:
        all_properties = all_properties.filter(purpose=purpose)

    context = {
        'properties': all_properties,
        'cities': cities,
        'selected_purpose': purpose,
        'banner': banner,
    }
    return render(request, 'properties/listings.html', context)


def property_detail(request, slug):
    prop = get_object_or_404(Property, slug=slug)
    related_properties = Property.objects.filter(
        city=prop.city, is_available=True
    ).exclude(id=prop.id)[:3]

    context = {
        'property': prop,
        'related_properties': related_properties,
    }
    return render(request, 'properties/property_detail.html', context)


def search(request):
    queryset = Property.objects.filter(is_available=True)
    cities = City.objects.all()
    societies = Society.objects.all()

    q = request.GET.get('q', '').strip()
    city_slug = request.GET.get('city', '')
    purpose = request.GET.get('purpose', '')
    prop_type = request.GET.get('type', '')
    area_unit = request.GET.get('unit', '')
    min_area = request.GET.get('min_area', '')
    max_price = request.GET.get('max_price', '')

    if q:
        queryset = queryset.filter(
            Q(title__icontains=q) |
            Q(desc__icontains=q) |
            Q(location_detail__icontains=q) |
            Q(society__name__icontains=q)
        )
    if city_slug:
        queryset = queryset.filter(city__slug=city_slug)
    if purpose:
        queryset = queryset.filter(purpose=purpose)
    if prop_type:
        queryset = queryset.filter(property_type=prop_type)
    if area_unit:
        queryset = queryset.filter(area_unit=area_unit)
    if min_area:
        queryset = queryset.filter(area_size__gte=min_area)
    if max_price:
        queryset = queryset.filter(price__lte=max_price)

    context = {
        'properties': queryset,
        'cities': cities,
        'societies': societies,
        'query': q,
    }
    return render(request, 'properties/search.html', context)


def inquiry_checkout(request, slug):
    prop = get_object_or_404(Property, slug=slug)
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        visit_date = request.POST.get('preferred_visit_date') or None
        message = request.POST.get('message', '')
        pay_token = request.POST.get('pay_token') == 'yes'
        token_amount = float(request.POST.get('token_amount') or 0)

        inquiry = Inquiry.objects.create(
            property=prop,
            full_name=full_name,
            email=email,
            phone=phone,
            preferred_visit_date=visit_date,
            message=message,
            token_amount=token_amount if pay_token else 0,
        )

        if pay_token and token_amount > 0:
            return redirect('properties:redirect_jazzcash', tracking_id=inquiry.tracking_id)

        return render(request, 'properties/payment_status.html', {
            'inquiry': inquiry,
            'success': True,
        })

    return render(request, 'properties/inquiry_checkout.html', {'property': prop})


def redirect_jazzcash(request, tracking_id):
    inquiry = get_object_or_404(Inquiry, tracking_id=tracking_id)
    context = {
        'inquiry': inquiry,
        'amount_pkr': inquiry.token_amount,
    }
    return render(request, 'properties/redirect_jazzcash.html', context)


@csrf_exempt
def payment_status(request):
    tracking_id = request.POST.get('tracking_id') or request.GET.get('tracking_id')
    inquiry = Inquiry.objects.filter(tracking_id__iexact=(tracking_id or '').strip()).first()
    success = request.POST.get('pp_ResponseCode') == '000' or request.GET.get('demo_success') == '1'

    if inquiry and success:
        inquiry.is_paid = True
        inquiry.status = 'token_paid'
        inquiry.jazzcash_txn_ref = request.POST.get('pp_TxnRefNo', 'DEMO-JC-REF')
        inquiry.save()

    return render(request, 'properties/payment_status.html', {
        'inquiry': inquiry,
        'success': success,
    })


def tracker(request):
    inquiry = None
    error = None

    data = request.GET if (request.GET.get('tracking_id') or request.GET.get('phone')) else request.POST
    raw_tracking_id = data.get('tracking_id', '').strip().upper()
    raw_phone = data.get('phone', '').strip()

    if raw_tracking_id or raw_phone:
        if not raw_tracking_id or not raw_phone:
            error = "Please enter both your Tracking ID and registered phone number."
        else:
            digits = re.sub(r'\D', '', raw_phone)
            last_10 = digits[-10:] if len(digits) >= 10 else digits

            candidate = Inquiry.objects.select_related(
                'property', 'property__city', 'property__society'
            ).filter(tracking_id__iexact=raw_tracking_id).first()

            if candidate:
                saved_digits = re.sub(r'\D', '', candidate.phone or '')
                if last_10 and saved_digits.endswith(last_10):
                    inquiry = candidate
                else:
                    error = "The phone number does not match our record for this Tracking ID."
            else:
                error = f"No application found with Tracking ID '{raw_tracking_id}'. Please double-check and try again."

    return render(request, 'properties/tracker.html', {
        'inquiry': inquiry,
        'error': error,
    })


def about(request):
    return render(request, 'properties/about.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        messages.success(request, f"Thank you, {name}! Your inquiry has been received. Our team will contact you shortly.")
        return redirect('properties:contact')
    return render(request, 'properties/contact.html')


def policy(request):
    return render(request, 'properties/policy.html')
