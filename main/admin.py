from django.contrib import admin
from .models import (
    PageContent, Course, GalleryImage, StudentOfTheMonth,
    Lead, ContactInfo, CarouselImage, AboutContent, Testimonial
)


@admin.register(PageContent)
class PageContentAdmin(admin.ModelAdmin):
    list_display = ['page', 'section', 'key', 'value_preview']
    list_filter = ['page', 'section']
    search_fields = ['key', 'value']
    ordering = ['page', 'section', 'key']

    def value_preview(self, obj):
        return obj.value[:100] + '...' if len(obj.value) > 100 else obj.value


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'duration_weeks', 'price', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'is_featured', 'display_order']
    list_filter = ['category', 'is_featured']
    search_fields = ['title', 'description']


@admin.register(StudentOfTheMonth)
class StudentOfTheMonthAdmin(admin.ModelAdmin):
    list_display = ['student_name', 'course', 'month', 'is_active']
    list_filter = ['is_active']
    search_fields = ['student_name', 'course']
    date_hierarchy = 'month'


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'course_interest', 'source', 'created_at', 'is_contacted']
    list_filter = ['course_interest', 'source', 'is_contacted', 'created_at']
    search_fields = ['name', 'email', 'phone', 'message']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']


@admin.register(ContactInfo)
class ContactInfoAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        # Only allow one contact info record
        return not ContactInfo.objects.exists()


@admin.register(CarouselImage)
class CarouselImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'display_order', 'is_active']
    list_filter = ['is_active']


@admin.register(AboutContent)
class AboutContentAdmin(admin.ModelAdmin):
    list_display = ['section_title', 'display_order']
    ordering = ['display_order']


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['student_name', 'course', 'is_active', 'display_order']
    list_filter = ['is_active']
