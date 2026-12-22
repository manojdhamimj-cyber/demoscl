try:
    from ckeditor.fields import RichTextField
except Exception:
    # Fallback to Django's TextField when django-ckeditor is not installed
    from django.db.models import TextField as RichTextField

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, URLValidator
from django.db import models
from django.utils.text import slugify
from django.urls import reverse
from taggit.managers import TaggableManager
from .utils import compress_image

# ==========================================
# CORE MODELS
# ==========================================

class BaseModel(models.Model):
    """Abstract base model for common fields"""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


# ==========================================
# SITE CONFIGURATION
# ==========================================

class SiteConfig(models.Model):
    """Global site configuration"""
    school_name = models.CharField(max_length=255, default="Premier School")
    school_logo = models.ImageField(upload_to="branding/", null=True, blank=True)
    principal_image = models.ImageField(upload_to="branding/", null=True, blank=True, help_text="Image of the principal for the about page")
    principal_message = models.TextField(blank=True)
    mission = models.TextField(blank=True)
    vision = models.TextField(blank=True)
    
    whatsapp_number = models.CharField(
        max_length=20, 
        blank=True, 
        help_text="Include country code e.g +1234567890"
    )
    
    # Primary Location (e.g. Grades 1-10)
    location_1_name = models.CharField(max_length=100, default="Primary Campus (Grades 1-10)")
    email = models.EmailField(blank=True, verbose_name="Primary Email")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Primary Phone")
    address = models.TextField(blank=True, verbose_name="Primary Address")
    
    # Secondary Location (e.g. Grades 11-12)
    location_2_name = models.CharField(max_length=100, default="Senior Campus (Grades 11-12)")
    email_2 = models.EmailField(blank=True, verbose_name="Secondary Email")
    phone_2 = models.CharField(max_length=20, blank=True, verbose_name="Secondary Phone")
    address_2 = models.TextField(blank=True, verbose_name="Secondary Address")
    
    facebook_url = models.URLField(blank=True, verbose_name="Primary Facebook")
    twitter_url = models.URLField(blank=True, verbose_name="Primary Twitter")
    instagram_url = models.URLField(blank=True, verbose_name="Primary Instagram")
    youtube_url = models.URLField(blank=True, verbose_name="Primary YouTube")

    # Secondary Location Socials
    facebook_url_2 = models.URLField(blank=True, verbose_name="Secondary Facebook")
    twitter_url_2 = models.URLField(blank=True, verbose_name="Secondary Twitter")
    instagram_url_2 = models.URLField(blank=True, verbose_name="Secondary Instagram")
    youtube_url_2 = models.URLField(blank=True, verbose_name="Secondary YouTube")
    
    meta_description = models.CharField(max_length=160, blank=True)
    meta_keywords = models.CharField(max_length=255, blank=True)
    
    google_analytics_id = models.CharField(max_length=50, blank=True)
    google_search_console = models.CharField(max_length=255, blank=True)

    def save(self, *args, **kwargs):
        # Compress logo if changed
        if self.school_logo:
             try:
                # Check if this is a new image
                if not self.pk or SiteConfig.objects.get(pk=self.pk).school_logo != self.school_logo:
                    self.school_logo = compress_image(self.school_logo)
             except SiteConfig.DoesNotExist:
                self.school_logo = compress_image(self.school_logo)
             except Exception:
                pass

        # Compress principal image if changed
        if self.principal_image:
             try:
                if not self.pk or SiteConfig.objects.get(pk=self.pk).principal_image != self.principal_image:
                    self.principal_image = compress_image(self.principal_image)
             except SiteConfig.DoesNotExist:
                self.principal_image = compress_image(self.principal_image)
             except Exception:
                pass

        super().save(*args, **kwargs)

    def __str__(self):
        return "Site Configuration"

    class Meta:
        verbose_name = "Site Configuration"
        verbose_name_plural = "Site Configuration"


# ==========================================
# NOTICES & ANNOUNCEMENTS
# ==========================================

from django.utils import timezone

class Notice(BaseModel):
    """School notices and announcements"""
    PRIORITY_CHOICES = [
        (3, "High"),
        (2, "Medium"),
        (1, "Low"),
    ]
    
    title = models.CharField(max_length=255)
    message = models.TextField()
    slug = models.SlugField(unique=True, blank=True)
    image = models.ImageField(upload_to="notices/", blank=True, null=True)
    priority = models.IntegerField(choices=PRIORITY_CHOICES, default=2)
    
    published_date = models.DateTimeField(default=timezone.now)
    valid_until = models.DateField(null=True, blank=True)
    
    def clean(self):
        if self.is_active and self.valid_until and self.published_date and self.valid_until < self.published_date.date():
            raise ValidationError("Valid until date must be after published date.")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        
        # Compress image if changed
        if self.image:
             try:
                if not self.pk or Notice.objects.get(pk=self.pk).image != self.image:
                    self.image = compress_image(self.image)
             except Notice.DoesNotExist:
                self.image = compress_image(self.image)
             except Exception:
                pass

        self.clean()
        super().save(*args, **kwargs)

    def get_priority_display(self):
        # Provide an explicit display mapping to satisfy static analyzers and mirror Django's behavior.
        return dict(self.PRIORITY_CHOICES).get(self.priority, str(self.priority))

    def __str__(self):
        return f"{self.title} (Priority: {self.get_priority_display()})"

    class Meta:
        ordering = ["-priority", "-published_date"]
        verbose_name_plural = "Notices"


# ==========================================
# BLOG & CONTENT
# ==========================================

class BlogCategory(models.Model):
    """Blog post categories"""
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Font Awesome icon class")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Blog Categories"


class Post(BaseModel):
    """Blog posts with SEO optimization"""
    author = models.CharField(max_length=255, default="Admin")
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    
    featured_image = models.ImageField(upload_to="posts/", blank=True, null=True)
    content = RichTextField()
    excerpt = models.TextField(max_length=500, blank=True, help_text="Short summary for preview")
    
    category = models.ForeignKey(BlogCategory, on_delete=models.SET_NULL, null=True, blank=True)
    tags = TaggableManager(blank=True)
    
    # SEO Fields
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    meta_keywords = models.CharField(max_length=255, blank=True)
    
    is_published = models.BooleanField(default=False)
    published_date = models.DateTimeField(null=True, blank=True)
    
    # Analytics
    views = models.IntegerField(default=0)
    featured = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if not self.meta_title:
            self.meta_title = self.title[:60]
        if not self.meta_description and self.excerpt:
            self.meta_description = self.excerpt[:160]
        
        # Compress featured image if changed
        if self.featured_image:
             try:
                if not self.pk or Post.objects.get(pk=self.pk).featured_image != self.featured_image:
                    self.featured_image = compress_image(self.featured_image)
             except Post.DoesNotExist:
                self.featured_image = compress_image(self.featured_image)
             except Exception:
                pass

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"/blog/{self.slug}/"

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-published_date", "-created_at"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["is_published", "-published_date"]),
        ]


# ==========================================
# STAFF & FACULTY
# ==========================================

class Staff(BaseModel):
    """School staff and faculty members"""
    DESIGNATION_CHOICES = [
        ("md", "Managing Director"),
        ("principal", "Principal"),
        ("vice_principal", "Vice Principal"),
        ("coordinator", "Coordinator"),
        ("teacher", "Teacher"),
        ("librarian", "Librarian"),
        ("accountant", "Accountant"),
        ("admin", "Administrative Staff"),
        ("gardener", "Gardener"),
        ("cleaner", "Cleaner / Housekeeping"),
        ("helper", "Helper / Peon"),
        ("canteen", "Canteen Staff"),
        ("security", "Security Guard"),
        ("driver", "Driver"),
        ("lab_assistant", "Lab Assistant"),
        ("it_admin", "IT Administrator"),
        ("nurse", "School Nurse"),
        ("coach", "Sports Coach"),
        ("support", "Support Staff"),
    ]

    CATEGORY_CHOICES = [
        ("upto_10", "Up to 10"),
        ("ece", "Early Childhood Education"),
        ("primary", "Primary"),
        ("lower_secondary", "Lower Secondary"),
        ("secondary", "Secondary"),
        ("higher_secondary", "Higher Secondary"),
        ("plus_2", "+2"),
        ("admin", "Administration"),
        ("support", "Support Staff"),
    ]
    
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    designation = models.CharField(max_length=50, choices=DESIGNATION_CHOICES)
    category = models.CharField(
        max_length=20, 
        choices=CATEGORY_CHOICES, 
        default="upto_10",
        help_text="Categorize staff into Up to 10 or +2 sections"
    )
    department = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    
    photo = models.ImageField(upload_to="staff/", blank=True, null=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    
    qualification = models.CharField(max_length=255, blank=True)
    experience_years = models.IntegerField(default=0)
    
    social_facebook = models.URLField(blank=True)
    social_twitter = models.URLField(blank=True)
    social_linkedin = models.URLField(blank=True)
    
    order = models.PositiveIntegerField(
        default=100, 
        help_text="Lower rank numbers (e.g., 1, 2, 3) appear first"
    )

    def save(self, *args, **kwargs):
        # Compress photo if changed
        if self.photo:
             try:
                if not self.pk or Staff.objects.get(pk=self.pk).photo != self.photo:
                    self.photo = compress_image(self.photo)
             except Staff.DoesNotExist:
                self.photo = compress_image(self.photo)
             except Exception:
                pass
        super().save(*args, **kwargs)

    def get_designation_display(self):
        # Provide an explicit display mapping for static analyzers and to mirror Django's behavior.
        return dict(self.DESIGNATION_CHOICES).get(self.designation, self.designation)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.get_designation_display()}"

    class Meta:
        ordering = ["order", "first_name"]


# ==========================================
# COURSES & ACADEMICS
# ==========================================

class Course(BaseModel):
    """School courses and classes"""
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    code = models.CharField(max_length=50, unique=True)
    
    description = models.TextField(blank=True)
    overview = RichTextField(blank=True)
    
    LEVEL_CHOICES = [
        ("ece", "Early Childhood Education"),
        ("primary", "Primary"),
        ("lower_secondary", "Lower Secondary"),
        ("secondary", "Secondary"),
        ("higher_secondary", "Higher Secondary"),
    ]

    level = models.CharField(
        max_length=50,
        choices=LEVEL_CHOICES,
        default="primary"
    )
    
    teacher = models.ForeignKey(
        Staff, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        limit_choices_to={"designation": "teacher"}
    )
    
    max_students = models.IntegerField(default=40)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    curriculum_file = models.FileField(
        upload_to="courses/curriculum/",
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx'])]
    )
    
    # SEO
    meta_description = models.CharField(max_length=160, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.code})"

    class Meta:
        ordering = ["level", "name"]


# ==========================================
# GALLERY & MEDIA
# ==========================================

class GalleryAlbum(BaseModel):
    """Image gallery albums"""
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    thumbnail = models.ImageField(upload_to="gallery/thumbnails/")
    event_date = models.DateField(null=True, blank=True)
    featured = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        
        # Compress thumbnail if changed
        if self.thumbnail:
             try:
                if not self.pk or GalleryAlbum.objects.get(pk=self.pk).thumbnail != self.thumbnail:
                    self.thumbnail = compress_image(self.thumbnail)
             except GalleryAlbum.DoesNotExist:
                self.thumbnail = compress_image(self.thumbnail)
             except Exception:
                pass

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-event_date", "-created_at"]


class GalleryImage(models.Model):
    """Images within gallery albums"""
    album = models.ForeignKey(GalleryAlbum, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="gallery/images/")
    caption = models.CharField(max_length=255, blank=True)
    alt_text = models.CharField(max_length=255, blank=True)
    order = models.IntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Compress image if changed
        if self.image:
             try:
                if not self.pk or GalleryImage.objects.get(pk=self.pk).image != self.image:
                    self.image = compress_image(self.image)
             except GalleryImage.DoesNotExist:
                self.image = compress_image(self.image)
             except Exception:
                pass
        super().save(*args, **kwargs)

    @property
    def get_image_url(self):
        if self.image:
            try:
                return self.image.url
            except Exception:
                pass
        return "https://images.unsplash.com/photo-1577896851231-70ef18881754?auto=format&fit=crop&w=600&q=80"

    class Meta:
        ordering = ["order", "-uploaded_at"]
        verbose_name_plural = "Gallery Images"


class MediaAsset(BaseModel):
    """Reusable media assets"""
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="media_assets/")
    alt_text = models.CharField(max_length=255)
    
    usage = models.CharField(
        max_length=50,
        choices=[
            ("banner", "Banner"),
            ("logo", "Logo"),
            ("icon", "Icon"),
            ("thumbnail", "Thumbnail"),
            ("other", "Other"),
        ],
        default="other"
    )

    def save(self, *args, **kwargs):
        # Compress image if changed
        if self.image:
             try:
                if not self.pk or MediaAsset.objects.get(pk=self.pk).image != self.image:
                    self.image = compress_image(self.image)
             except MediaAsset.DoesNotExist:
                self.image = compress_image(self.image)
             except Exception:
                pass
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Media Assets"


# ==========================================
# EVENTS & CALENDAR
# ==========================================

class Event(BaseModel):
    """School events and important dates"""
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    description = RichTextField()
    
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)
    
    location = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to="events/", blank=True, null=True)
    
    event_type = models.CharField(
        max_length=50,
        choices=[
            ("academic", "Academic"),
            ("sports", "Sports"),
            ("cultural", "Cultural"),
            ("administrative", "Administrative"),
            ("holiday", "Holiday"),
            ("other", "Other"),
        ],
        default="other"
    )
    
    is_featured = models.BooleanField(default=False)
    capacity = models.IntegerField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        
        # Compress image if changed
        if self.image:
             try:
                if not self.pk or Event.objects.get(pk=self.pk).image != self.image:
                    self.image = compress_image(self.image)
             except Event.DoesNotExist:
                self.image = compress_image(self.image)
             except Exception:
                pass

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["start_date"]
        indexes = [
            models.Index(fields=["start_date"]),
            models.Index(fields=["is_active", "start_date"]),
        ]

# ==========================================
# NEWSLETTER SUBSCRIPTION
# ==========================================

class Newsletter(models.Model):
    """Email newsletter subscriptions"""
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.email
    
    class Meta:
        ordering = ["-subscribed_at"]
# ==========================================
# ADMISSIONS & CONTACT
# ==========================================

class AdmissionForm(models.Model):
    """Admission application forms"""
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("under_review", "Under Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]
    
    # Student Info
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    
    # Current Education
    current_school = models.CharField(max_length=255)
    current_grade = models.CharField(max_length=50)
    applying_for_grade = models.CharField(max_length=50)
    
    # Parent/Guardian Info
    parent_name = models.CharField(max_length=255)
    parent_phone = models.CharField(max_length=20)
    parent_email = models.EmailField()
    parent_occupation = models.CharField(max_length=255, blank=True)
    
    # Additional Info
    message = models.TextField(blank=True)
    
    # Admin Fields
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    def get_status_display(self):
        # Provide an explicit display mapping to satisfy static analyzers and mirror Django's behavior.
        return dict(self.STATUS_CHOICES).get(self.status, self.status)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.get_status_display()}"

    class Meta:
        ordering = ["-submitted_at"]
        verbose_name_plural = "Admission Forms"
        indexes = [
            models.Index(fields=["status", "-submitted_at"]),
        ]


class ContactMessage(models.Model):
    """Contact form submissions"""
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=255)
    message = models.TextField()
    
    is_read = models.BooleanField(default=False)
    replied = models.BooleanField(default=False)
    
    submitted_at = models.DateTimeField(auto_now_add=True)
    replied_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"

    class Meta:
        ordering = ["-submitted_at"]
        indexes = [
            models.Index(fields=["is_read", "-submitted_at"]),
        ]


# ==========================================
# TESTIMONIALS
# ==========================================

class Testimonial(BaseModel):
    """Student/Parent testimonials"""
    ROLE_CHOICES = [
        ("Student", "Student"),
        ("Parent", "Parent"),
        ("Alumni", "Alumni"),
        ("Teacher", "Teacher"),
        ("Other", "Other"),
    ]

    author_name = models.CharField(max_length=255, verbose_name="Name")
    author_image = models.ImageField(upload_to="testimonials/", blank=True, null=True, verbose_name="Image")
    author_role = models.CharField(
        max_length=255, 
        blank=True, 
        choices=ROLE_CHOICES,
        default="Student",
        verbose_name="Type"
    )
    
    content = models.TextField(verbose_name="Message")
    # choices must be (value, label) where the label is a string to satisfy type checkers
    rating = models.IntegerField(choices=[(i, str(i)) for i in range(1, 6)], default=5)
    
    featured = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        # Compress author image if changed
        if self.author_image:
             try:
                if not self.pk or Testimonial.objects.get(pk=self.pk).author_image != self.author_image:
                    self.author_image = compress_image(self.author_image)
             except Testimonial.DoesNotExist:
                self.author_image = compress_image(self.author_image)
             except Exception:
                pass
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Testimonial by {self.author_name}"

    class Meta:
        ordering = ["-featured", "-created_at"]


# ==========================================
# FAQ
# ==========================================

class FAQ(BaseModel):
    """Frequently asked questions"""
    question = models.CharField(max_length=255)
    answer = RichTextField()
    category = models.CharField(
        max_length=50,
        choices=[
            ("admissions", "Admissions"),
            ("academics", "Academics"),
            ("facilities", "Facilities"),
            ("general", "General"),
        ],
        default="general"
    )
    order = models.IntegerField(default=0)

    def __str__(self):
        return self.question

    class Meta:
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"
        ordering = ["category", "order"]


# ==========================================
# SEO MODELS
# ==========================================

class SEOMetaTags(models.Model):
    """Custom SEO meta tags for pages"""
    page_name = models.CharField(max_length=255, unique=True)
    title = models.CharField(max_length=60)
    description = models.CharField(max_length=160)
    keywords = models.CharField(max_length=255, blank=True)
    og_image = models.ImageField(upload_to="seo/", blank=True, null=True)
    
    def save(self, *args, **kwargs):
        # Compress og_image if changed
        if self.og_image:
             try:
                if not self.pk or SEOMetaTags.objects.get(pk=self.pk).og_image != self.og_image:
                    self.og_image = compress_image(self.og_image)
             except SEOMetaTags.DoesNotExist:
                self.og_image = compress_image(self.og_image)
             except Exception:
                pass
        super().save(*args, **kwargs)

    def __str__(self):
        return self.page_name

    class Meta:
        verbose_name = "SEO Meta Tag"
        verbose_name_plural = "SEO Meta Tags"
        

# Add this to your models.py file after the SiteConfig model

# ==========================================
# HERO IMAGES (for homepage slideshow)
# ==========================================

class HeroImage(BaseModel):
    """Hero section images for homepage slideshow"""
    title = models.CharField(max_length=255, help_text="Image title/description")
    image = models.ImageField(
        upload_to="hero/", 
        help_text="Recommended size: 1920x1080px"
    )
    order = models.IntegerField(
        default=0, 
        help_text="Display order (lower numbers appear first)"
    )
    
    def save(self, *args, **kwargs):
        # Compress image if changed
        if self.image:
             try:
                if not self.pk or HeroImage.objects.get(pk=self.pk).image != self.image:
                    self.image = compress_image(self.image)
             except HeroImage.DoesNotExist:
                self.image = compress_image(self.image)
             except Exception:
                pass
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} (Order: {self.order})"
    
    class Meta:
        ordering = ['order', '-created_at']
        verbose_name = "Hero Image"
        verbose_name_plural = "Hero Images"


# ==========================================
# ACADEMICS - EXAM ROUTINES
# ==========================================

class ExamRoutine(BaseModel):
    LEVEL_CHOICES = [
        ('ece', 'Early Childhood Education'),
        ('primary', 'Primary'),
        ('lower_secondary', 'Lower Secondary'),
        ('secondary', 'Secondary'),
        ('higher_secondary', 'Higher Secondary'),
    ]

    title = models.CharField(max_length=200)
    level = models.CharField(
        max_length=50, 
        choices=LEVEL_CHOICES, 
        default='secondary'
    )
    description = models.TextField(blank=True, null=True)
    file = models.FileField(
        upload_to='routines/',
        help_text="Upload PDF or image of exam routine"
    )
    published_date = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=True)
    
    def __str__(self):
        return self.title
        
    @property
    def is_image(self):
        if not self.file:
            return False
        return self.file.name.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))
        
    @property
    def is_pdf(self):
        if not self.file:
            return False
        return self.file.name.lower().endswith('.pdf')
    
    @property
    def is_office(self):
        if not self.file:
            return False
        return self.file.name.lower().endswith(('.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx'))
    
    @property
    def extension(self):
        if not self.file:
            return ""
        return self.file.name.split('.')[-1].upper()
    
    @property
    def icon_class(self):
        ext = self.extension.lower()
        if ext == 'pdf':
            return 'fa-file-pdf text-danger'
        if ext in ['doc', 'docx']:
            return 'fa-file-word text-primary'
        if ext in ['xls', 'xlsx']:
            return 'fa-file-excel text-success'
        if ext in ['ppt', 'pptx']:
            return 'fa-file-powerpoint text-warning'
        return 'fa-file-alt text-secondary'
    
    class Meta:
        ordering = ['-published_date']
        verbose_name = "Exam Routine"
        verbose_name_plural = "Exam Routines"


# ==========================================
# ACADEMICS - EXAM RESULTS
# ==========================================

class ResultBatch(models.Model):
    """Batch of exam results (e.g., SEE 2081, Class 10 Final 2081)"""
    LEVEL_CHOICES = [
        ('ece', 'Early Childhood Education'),
        ('primary', 'Primary'),
        ('lower_secondary', 'Lower Secondary'),
        ('secondary', 'Secondary'),
        ('higher_secondary', 'Higher Secondary'),
        ('upto_10', 'Upto 10 Result'),
        ('plus_2', '+2 Result'),
        ('bachelors', 'Bachelors'),
        ('masters', 'Masters'),
    ]
    
    title = models.CharField(max_length=200)
    level = models.CharField(max_length=50, choices=LEVEL_CHOICES, default='secondary')
    academic_year = models.CharField(max_length=20, help_text="e.g., 2081, 2024")
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    is_published = models.BooleanField(
        default=False,
        help_text="Check this to make results visible to students"
    )
    csv_file = models.FileField(
        upload_to='results/',
        blank=True,
        null=True,
        help_text="Upload CSV or Excel (.xlsx) file with student results"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.title}-{self.academic_year}")
            self.slug = base_slug
            counter = 1
            while ResultBatch.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{base_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.title} ({self.get_level_display()})"
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Result Batch"
        verbose_name_plural = "Result Batches"


class StudentResult(models.Model):
    """Individual student result within a batch"""
    batch = models.ForeignKey(
        ResultBatch,
        on_delete=models.CASCADE,
        related_name='results'
    )
    roll_number = models.CharField(max_length=50)
    name = models.CharField(max_length=200)
    dob = models.DateField(null=True, blank=True, help_text="Date of Birth for verification (optional)")
    result_data = models.JSONField(
        default=dict,
        help_text="Subject-wise marks stored as JSON"
    )
    total_marks = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    gpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    grade = models.CharField(max_length=10, blank=True)
    division = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.roll_number}"
    
    class Meta:
        ordering = ['roll_number']
        unique_together = ['batch', 'roll_number']
        verbose_name = "Student Result"
        verbose_name_plural = "Student Results"


# ==========================================
# PUSH NOTIFICATIONS
# ==========================================

class PushSubscription(models.Model):
    """Web Push subscription storage for PWA notifications"""
    endpoint = models.TextField(unique=True)
    p256dh = models.CharField(max_length=255, help_text="Public key for encryption")
    auth = models.CharField(max_length=255, help_text="Auth secret")
    user_agent = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        # Show truncated endpoint for readability
        return f"Subscription: {self.endpoint[:50]}..."
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Push Subscription"
        verbose_name_plural = "Push Subscriptions"


# ==========================================
# CAREERS & JOBS
# ==========================================

class Career(BaseModel):
    """Job openings and career opportunities"""
    JOB_TYPES = [
        ("full_time", "Full Time"),
        ("part_time", "Part Time"),
        ("contract", "Contract"),
        ("internship", "Internship"),
    ]
    
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    description = RichTextField()
    requirements = RichTextField(blank=True)
    
    job_type = models.CharField(max_length=50, choices=JOB_TYPES, default="full_time")
    location = models.CharField(max_length=255, default="Mahendranagar, Nepal", help_text="e.g. Mahendranagar, Nepal")
    salary_range = models.CharField(max_length=100, blank=True, help_text="e.g. Rs. 30,000 - 50,000")
    
    deadline = models.DateField(null=True, blank=True, help_text="e.g. 2026-02-17")
    is_published = models.BooleanField(default=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('career_detail', kwargs={'slug': self.slug})

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Job Opening"
        verbose_name_plural = "Job Openings"


class JobApplication(BaseModel):
    """Job applications submitted through the careers page"""
    job = models.ForeignKey(Career, on_delete=models.CASCADE, related_name="applications")
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    resume = models.FileField(upload_to="resumes/", help_text="Upload your CV/Resume (PDF/Doc)")
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('reviewed', 'Reviewed'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
    ], default='pending')

    def __str__(self):
        return f"{self.full_name} - {self.job.title}"

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Job Application"
        verbose_name_plural = "Job Applications"


class NotificationLog(models.Model):
    """Log of sent push notifications"""
    NOTIFICATION_TYPES = [
        ('post', 'Blog Post'),
        ('result', 'Exam Result'),
        ('routine', 'Exam Routine'),
        ('notice', 'Notice'),
        ('event', 'Event'),
        ('career', 'Career'),
    ]
    
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=255)
    body = models.TextField()
    url = models.CharField(max_length=500, blank=True)
    content_id = models.IntegerField(help_text="ID of the related content object")
    sent_at = models.DateTimeField(auto_now_add=True)
    success_count = models.IntegerField(default=0)
    failure_count = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.get_notification_type_display()}: {self.title}"
    
    class Meta:
        ordering = ['-sent_at']
        verbose_name = "Notification Log"
        verbose_name_plural = "Notification Logs"


class AcademicLevelCard(BaseModel):
    """Showcase activity cards for academic levels displayed on the Courses page"""
    title = models.CharField(max_length=150, help_text="Card Title e.g. Foundational Learning")
    badge_text = models.CharField(max_length=100, help_text="Badge text e.g. ECE & Primary")
    badge_color = models.CharField(max_length=50, default="primary", help_text="primary, success, warning, info, dark")
    description = models.TextField(help_text="Card description")
    image = models.ImageField(upload_to="academic_levels/", blank=True, null=True)
    image_url = models.URLField(blank=True, help_text="Unsplash or external fallback URL if image file is not uploaded")
    email_contact = models.EmailField(blank=True, help_text="Optional contact email e.g. adarshvidyaniketanss@gmail.com")
    order = models.PositiveIntegerField(default=0, help_text="Display order")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'created_at']
        verbose_name = "Academic Level Card"
        verbose_name_plural = "Academic Level Cards"

    def __str__(self):
        return f"{self.badge_text} - {self.title}"

    @property
    def get_image_url(self):
        if self.image:
            return self.image.url
        return self.image_url or "https://images.unsplash.com/photo-1503676260728-1c00da094a0b?auto=format&fit=crop&w=600&q=80"