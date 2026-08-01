from django.urls import path
from . import views

urlpatterns = [
    # Public pages
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('gallery/', views.gallery_view, name='gallery'),
    path('courses/', views.courses_view, name='courses'),

    # API
    path('api/lead/submit/', views.lead_submit_api, name='lead_submit_api'),

    # Admin authentication
    path('admin/login/', views.admin_login_view, name='admin_login'),
    path('admin/logout/', views.admin_logout_view, name='admin_logout'),

    # Admin dashboard
    path('admin/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),

    # Content management
    path('admin/content/', views.manage_content_view, name='manage_content'),
    path('admin/courses/', views.manage_courses_view, name='manage_courses'),
    path('admin/gallery/', views.manage_gallery_view, name='manage_gallery'),
    path('admin/leads/', views.manage_leads_view, name='manage_leads'),
    path('admin/students/', views.manage_students_view, name='manage_students'),
    path('admin/carousel/', views.manage_carousel_view, name='manage_carousel'),
    path('admin/testimonials/', views.manage_testimonials_view, name='manage_testimonials'),
    path('admin/instructors/', views.manage_instructors_view, name='manage_instructors'),
    path('admin/contact/', views.manage_contact_view, name='manage_contact'),
]
