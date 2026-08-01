from .models import Course, ContactInfo


def active_courses(request):
    return {
        'lead_form_courses': Course.objects.filter(is_active=True).order_by('display_order', 'title'),
    }


def site_contact_info(request):
    return {
        'contact_info': ContactInfo.objects.first(),
    }
