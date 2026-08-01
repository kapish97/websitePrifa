import random

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Count
from django.core.paginator import Paginator
from .models import (
    PageContent, Course, GalleryImage, StudentOfTheMonth,
    Lead, ContactInfo, CarouselImage, AboutContent, Testimonial, Instructor
)


# ============================================================
# PUBLIC VIEWS
# ============================================================

def home_view(request):
    """Home page with all sections."""
    # Get carousel images
    carousel_images = CarouselImage.objects.filter(is_active=True)[:5]

    # Get active courses
    courses = Course.objects.filter(is_active=True)[:3]

    # Get student of the month
    student_of_month = StudentOfTheMonth.objects.filter(is_active=True).first()

    # Get featured gallery images
    featured_gallery = GalleryImage.objects.filter(is_featured=True)[:6]

    # Get testimonials
    testimonials = Testimonial.objects.filter(is_active=True)[:5]

    # Get contact info for WhatsApp
    contact_info = ContactInfo.objects.first()

    # Pick a random gallery image for the lead form section, changes on every page load
    gallery_pool = list(GalleryImage.objects.all())
    lead_image = random.choice(gallery_pool) if gallery_pool else None

    context = {
        'carousel_images': carousel_images,
        'courses': courses,
        'student_of_month': student_of_month,
        'featured_gallery': featured_gallery,
        'testimonials': testimonials,
        'contact_info': contact_info,
        'lead_image': lead_image,
    }
    return render(request, 'main/home.html', context)


def about_view(request):
    """About Us page."""
    about_sections = list(AboutContent.objects.all())
    testimonials = Testimonial.objects.filter(is_active=True)
    instructors = Instructor.objects.filter(is_active=True)

    # Fill in a random gallery photo for any section without its own image,
    # and for the default fallback content, so images vary on each page load.
    gallery_pool = list(GalleryImage.objects.all())
    if gallery_pool:
        for section in about_sections:
            if not section.image:
                section.random_image = random.choice(gallery_pool)
        empty_about_images = random.sample(gallery_pool, min(3, len(gallery_pool)))
    else:
        empty_about_images = []

    context = {
        'about_sections': about_sections,
        'empty_about_images': empty_about_images,
        'testimonials': testimonials,
        'instructors': instructors,
    }
    return render(request, 'main/about.html', context)


def contact_view(request):
    """Contact Us page."""
    contact_info = ContactInfo.objects.first()

    if request.method == 'POST':
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        course_interest = request.POST.get('course_interest', 'not_sure')
        message = request.POST.get('message', '')

        if name and email:
            Lead.objects.create(
                name=name,
                email=email,
                phone=phone,
                course_interest=course_interest,
                message=message,
                source='website'
            )
            messages.success(request, 'Thank you! We will contact you soon.')
            return redirect('contact')
        else:
            messages.error(request, 'Please fill in all required fields.')

    context = {
        'contact_info': contact_info,
    }
    return render(request, 'main/contact.html', context)


def gallery_view(request):
    """Gallery page with category filter."""
    category = request.GET.get('category', '')

    if category:
        images = GalleryImage.objects.filter(category=category)
    else:
        images = GalleryImage.objects.all()

    # Get category counts
    categories = GalleryImage.objects.values('category').annotate(count=Count('id'))

    context = {
        'images': images,
        'categories': categories,
        'active_category': category,
    }
    return render(request, 'main/gallery.html', context)


def courses_view(request):
    """Courses offered page."""
    category = request.GET.get('category', '')

    if category:
        courses = Course.objects.filter(category=category, is_active=True)
    else:
        courses = Course.objects.filter(is_active=True)

    context = {
        'courses': courses,
        'active_category': category,
    }
    return render(request, 'main/courses.html', context)


# ============================================================
# API VIEWS
# ============================================================

@require_http_methods(["POST"])
def lead_submit_api(request):
    """AJAX endpoint for lead form submission."""
    name = request.POST.get('name', '')
    email = request.POST.get('email', '')
    phone = request.POST.get('phone', '')
    course_interest = request.POST.get('course_interest', 'not_sure')
    message = request.POST.get('message', '')
    source = request.POST.get('source', 'website')

    if not name or not email:
        return JsonResponse({'success': False, 'error': 'Name and email are required.'}, status=400)

    try:
        Lead.objects.create(
            name=name,
            email=email,
            phone=phone,
            course_interest=course_interest,
            message=message,
            source=source
        )
        return JsonResponse({'success': True, 'message': 'Thank you! We will contact you soon.'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============================================================
# CUSTOM ADMIN VIEWS
# ============================================================

def admin_login_view(request):
    """Custom admin login page."""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid credentials or insufficient permissions.')

    return render(request, 'main/admin/login.html')


def admin_logout_view(request):
    """Logout and redirect to home."""
    logout(request)
    return redirect('home')


@login_required
def admin_dashboard_view(request):
    """Admin dashboard with overview stats."""
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('home')

    # Stats
    total_leads = Lead.objects.count()
    total_courses = Course.objects.count()
    total_gallery = GalleryImage.objects.count()
    total_students = StudentOfTheMonth.objects.count()

    # Recent leads
    recent_leads = Lead.objects.all()[:10]

    # Leads by course
    leads_by_course = Lead.objects.values('course_interest').annotate(count=Count('id'))

    context = {
        'total_leads': total_leads,
        'total_courses': total_courses,
        'total_gallery': total_gallery,
        'total_students': total_students,
        'recent_leads': recent_leads,
        'leads_by_course': leads_by_course,
    }
    return render(request, 'main/admin/dashboard.html', context)


@login_required
def manage_content_view(request):
    """Manage page content."""
    if not request.user.is_staff:
        return redirect('home')

    contents = PageContent.objects.all()

    if request.method == 'POST':
        content_id = request.POST.get('content_id')
        value = request.POST.get('value')

        if content_id and value is not None:
            content = get_object_or_404(PageContent, id=content_id)
            content.value = value
            content.save()
            messages.success(request, 'Content updated successfully.')
            return redirect('manage_content')

    context = {
        'contents': contents,
    }
    return render(request, 'main/admin/content.html', context)


@login_required
def manage_courses_view(request):
    """Manage courses - CRUD."""
    if not request.user.is_staff:
        return redirect('home')

    courses = Course.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'delete':
            course_id = request.POST.get('course_id')
            course = get_object_or_404(Course, id=course_id)
            course.delete()
            messages.success(request, 'Course deleted successfully.')
            return redirect('manage_courses')

        elif action == 'add' or action == 'edit':
            course_id = request.POST.get('course_id')
            course = get_object_or_404(Course, id=course_id) if course_id else Course()

            course.title = request.POST.get('title', '')
            course.slug = request.POST.get('slug', '')
            course.category = request.POST.get('category', 'certificate')
            course.description = request.POST.get('description', '')
            course.syllabus = request.POST.get('syllabus', '')
            course.duration_weeks = request.POST.get('duration_weeks', 4)
            course.price = request.POST.get('price', 0)
            course.is_active = request.POST.get('is_active') == 'on'
            course.display_order = request.POST.get('display_order', 0)

            if 'image' in request.FILES:
                course.image = request.FILES['image']

            course.save()
            messages.success(request, f'Course {"updated" if course_id else "added"} successfully.')
            return redirect('manage_courses')

    context = {
        'courses': courses,
    }
    return render(request, 'main/admin/courses.html', context)


@login_required
def manage_gallery_view(request):
    """Manage gallery images - CRUD."""
    if not request.user.is_staff:
        return redirect('home')

    images = GalleryImage.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'delete':
            image_id = request.POST.get('image_id')
            image = get_object_or_404(GalleryImage, id=image_id)
            image.delete()
            messages.success(request, 'Image deleted successfully.')
            return redirect('manage_gallery')

        elif action == 'add' or action == 'edit':
            image_id = request.POST.get('image_id')
            image = get_object_or_404(GalleryImage, id=image_id) if image_id else GalleryImage()

            image.title = request.POST.get('title', '')
            image.category = request.POST.get('category', 'artworks')
            image.description = request.POST.get('description', '')
            image.is_featured = request.POST.get('is_featured') == 'on'
            image.display_order = request.POST.get('display_order', 0)

            if 'image' in request.FILES:
                image.image = request.FILES['image']

            image.save()
            messages.success(request, f'Image {"updated" if image_id else "added"} successfully.')
            return redirect('manage_gallery')

    context = {
        'images': images,
    }
    return render(request, 'main/admin/gallery.html', context)


@login_required
def manage_leads_view(request):
    """Manage leads - view and mark as contacted."""
    if not request.user.is_staff:
        return redirect('home')

    leads = Lead.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'mark_contacted':
            lead_id = request.POST.get('lead_id')
            lead = get_object_or_404(Lead, id=lead_id)
            lead.is_contacted = True
            lead.save()
            messages.success(request, 'Lead marked as contacted.')
            return redirect('manage_leads')

        elif action == 'delete':
            lead_id = request.POST.get('lead_id')
            lead = get_object_or_404(Lead, id=lead_id)
            lead.delete()
            messages.success(request, 'Lead deleted.')
            return redirect('manage_leads')

        elif action == 'add_note':
            lead_id = request.POST.get('lead_id')
            lead = get_object_or_404(Lead, id=lead_id)
            lead.notes = request.POST.get('notes', '')
            lead.save()
            messages.success(request, 'Note added.')
            return redirect('manage_leads')

    # Pagination
    paginator = Paginator(leads, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'leads': page_obj,
        'page_obj': page_obj,
    }
    return render(request, 'main/admin/leads.html', context)


@login_required
def manage_students_view(request):
    """Manage students of the month - CRUD."""
    if not request.user.is_staff:
        return redirect('home')

    students = StudentOfTheMonth.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'delete':
            student_id = request.POST.get('student_id')
            student = get_object_or_404(StudentOfTheMonth, id=student_id)
            student.delete()
            messages.success(request, 'Student record deleted.')
            return redirect('manage_students')

        elif action == 'add' or action == 'edit':
            student_id = request.POST.get('student_id')
            student = get_object_or_404(StudentOfTheMonth, id=student_id) if student_id else StudentOfTheMonth()

            student.student_name = request.POST.get('student_name', '')
            student.course = request.POST.get('course', '')
            student.achievement = request.POST.get('achievement', '')
            student.month = request.POST.get('month')
            student.is_active = request.POST.get('is_active') == 'on'

            if 'image' in request.FILES:
                student.image = request.FILES['image']

            student.save()
            messages.success(request, f'Student record {"updated" if student_id else "added"} successfully.')
            return redirect('manage_students')

    context = {
        'students': students,
    }
    return render(request, 'main/admin/students.html', context)


@login_required
def manage_carousel_view(request):
    """Manage carousel images."""
    if not request.user.is_staff:
        return redirect('home')

    images = CarouselImage.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'delete':
            image_id = request.POST.get('image_id')
            image = get_object_or_404(CarouselImage, id=image_id)
            image.delete()
            messages.success(request, 'Carousel image deleted.')
            return redirect('manage_carousel')

        elif action == 'add' or action == 'edit':
            image_id = request.POST.get('image_id')
            image = get_object_or_404(CarouselImage, id=image_id) if image_id else CarouselImage()

            image.title = request.POST.get('title', '')
            image.subtitle = request.POST.get('subtitle', '')
            image.display_order = request.POST.get('display_order', 0)
            image.is_active = request.POST.get('is_active') == 'on'

            if 'image' in request.FILES:
                image.image = request.FILES['image']

            image.save()
            messages.success(request, f'Carousel image {"updated" if image_id else "added"}.')
            return redirect('manage_carousel')

    context = {
        'images': images,
    }
    return render(request, 'main/admin/carousel.html', context)


@login_required
def manage_instructors_view(request):
    """Manage instructors."""
    if not request.user.is_staff:
        return redirect('home')

    instructors = Instructor.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'delete':
            instructor_id = request.POST.get('instructor_id')
            instructor = get_object_or_404(Instructor, id=instructor_id)
            instructor.delete()
            messages.success(request, 'Instructor deleted.')
            return redirect('manage_instructors')

        elif action == 'add' or action == 'edit':
            instructor_id = request.POST.get('instructor_id')
            instructor = get_object_or_404(Instructor, id=instructor_id) if instructor_id else Instructor()

            instructor.name = request.POST.get('name', '')
            instructor.role = request.POST.get('role', '')
            instructor.bio = request.POST.get('bio', '')
            instructor.is_active = request.POST.get('is_active') == 'on'
            instructor.display_order = request.POST.get('display_order', 0)

            if 'photo' in request.FILES:
                instructor.photo = request.FILES['photo']

            instructor.save()
            messages.success(request, f'Instructor {"updated" if instructor_id else "added"}.')
            return redirect('manage_instructors')

    context = {
        'instructors': instructors,
    }
    return render(request, 'main/admin/instructors.html', context)


@login_required
def manage_testimonials_view(request):
    """Manage testimonials."""
    if not request.user.is_staff:
        return redirect('home')

    testimonials = Testimonial.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'delete':
            testimonial_id = request.POST.get('testimonial_id')
            testimonial = get_object_or_404(Testimonial, id=testimonial_id)
            testimonial.delete()
            messages.success(request, 'Testimonial deleted.')
            return redirect('manage_testimonials')

        elif action == 'add' or action == 'edit':
            testimonial_id = request.POST.get('testimonial_id')
            testimonial = get_object_or_404(Testimonial, id=testimonial_id) if testimonial_id else Testimonial()

            testimonial.student_name = request.POST.get('student_name', '')
            testimonial.course = request.POST.get('course', '')
            testimonial.quote = request.POST.get('quote', '')
            testimonial.is_active = request.POST.get('is_active') == 'on'
            testimonial.display_order = request.POST.get('display_order', 0)

            if 'image' in request.FILES:
                testimonial.image = request.FILES['image']

            testimonial.save()
            messages.success(request, f'Testimonial {"updated" if testimonial_id else "added"}.')
            return redirect('manage_testimonials')

    context = {
        'testimonials': testimonials,
    }
    return render(request, 'main/admin/testimonials.html', context)


@login_required
def manage_contact_view(request):
    """Manage contact info."""
    if not request.user.is_staff:
        return redirect('home')

    contact_info, created = ContactInfo.objects.get_or_create(
        defaults={
            'address': '',
            'phone': '',
            'email': '',
            'whatsapp_number': '',
        }
    )

    if request.method == 'POST':
        contact_info.address = request.POST.get('address', '')
        contact_info.phone = request.POST.get('phone', '')
        contact_info.email = request.POST.get('email', '')
        contact_info.whatsapp_number = request.POST.get('whatsapp_number', '')
        contact_info.instagram = request.POST.get('instagram', '')
        contact_info.youtube = request.POST.get('youtube', '')
        contact_info.pinterest = request.POST.get('pinterest', '')
        contact_info.save()
        messages.success(request, 'Contact information updated.')
        return redirect('manage_contact')

    context = {
        'contact_info': contact_info,
    }
    return render(request, 'main/admin/contact.html', context)
