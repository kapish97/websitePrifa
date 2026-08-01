from .models import Course


def active_courses(request):
    return {
        'lead_form_courses': Course.objects.filter(is_active=True).order_by('display_order', 'title'),
    }
