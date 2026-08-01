from django.db import models
from django.core.mail import send_mail
from django.conf import settings


class PageContent(models.Model):
    page = models.CharField(max_length=50)
    section = models.CharField(max_length=50)
    key = models.CharField(max_length=100)
    value = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['page', 'section', 'key']
        ordering = ['page', 'section', 'key']

    def __str__(self):
        return f"{self.page}.{self.section}.{self.key}"


class Course(models.Model):
    CATEGORY_CHOICES = [
        ('masters', "Master's"),
        ('bachelors', "Bachelor's"),
        ('diploma', 'Diploma'),
        ('certificate', 'Certificate Course'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField()
    syllabus = models.TextField(help_text="Markdown-supported syllabus", blank=True)
    duration_weeks = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='courses/', blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'title']

    def __str__(self):
        return self.title

    @property
    def syllabus_list(self):
        return [line.strip() for line in self.syllabus.splitlines() if line.strip()]


class GalleryImage(models.Model):
    CATEGORY_CHOICES = [
        ('campus', 'Campus'),
        ('artworks', 'Artworks'),
        ('exhibition', 'Exhibition'),
        ('events', 'Events'),
        ('tours', 'Tours'),
    ]

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    image = models.ImageField(upload_to='gallery/')
    description = models.TextField(blank=True)
    is_featured = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.category})"


class StudentOfTheMonth(models.Model):
    student_name = models.CharField(max_length=200)
    course = models.CharField(max_length=200)
    achievement = models.TextField()
    image = models.ImageField(upload_to='students/')
    month = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-month']
        verbose_name_plural = 'Students of the Month'

    def __str__(self):
        return f"{self.student_name} - {self.month.strftime('%B %Y')}"


def _course_interest_choices():
    # Django evaluates model field choices during its system checks, which run
    # before migrations on a fresh database (no tables yet) - fail gracefully.
    try:
        choices = [(c.title, c.title) for c in Course.objects.filter(is_active=True).order_by('display_order', 'title')]
    except Exception:
        choices = []
    choices.append(('not_sure', 'Not Sure Yet'))
    return choices


class Lead(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    course_interest = models.CharField(max_length=200, choices=_course_interest_choices)
    message = models.TextField(blank=True)
    source = models.CharField(max_length=50, default='website')
    created_at = models.DateTimeField(auto_now_add=True)
    is_contacted = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.course_interest}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            self.send_notification_email()

    def send_notification_email(self):
        try:
            send_mail(
                subject=f'New Lead: {self.name}',
                message=f"""New lead submission:

Name: {self.name}
Email: {self.email}
Phone: {self.phone}
Course Interest: {self.get_course_interest_display()}
Message: {self.message}
Source: {self.source}
Submitted: {self.created_at}
""",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.ADMIN_EMAIL],
                fail_silently=True,
            )
        except Exception:
            pass


class ContactInfo(models.Model):
    address = models.TextField()
    phone = models.CharField(max_length=50)
    email = models.EmailField()
    whatsapp_number = models.CharField(max_length=20, help_text="With country code, e.g., 911234567890")
    instagram = models.URLField(blank=True)
    youtube = models.URLField(blank=True)
    pinterest = models.URLField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "Contact Information"


class CarouselImage(models.Model):
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    image = models.ImageField(upload_to='carousel/')
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order']

    def __str__(self):
        return self.title


class AboutContent(models.Model):
    section_title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='about/', blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order']

    def __str__(self):
        return self.section_title


class Instructor(models.Model):
    name = models.CharField(max_length=200)
    role = models.CharField(max_length=200, help_text="e.g., Lead Instructor - Oil Painting")
    photo = models.ImageField(upload_to='instructors/', blank=True)
    bio = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', 'name']

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    student_name = models.CharField(max_length=200)
    course = models.CharField(max_length=200)
    quote = models.TextField()
    image = models.ImageField(upload_to='testimonials/', blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order']

    def __str__(self):
        return f"{self.student_name} - {self.course}"
