from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import random

from .models import (AcademicLevelCard, FAQ, AdmissionForm, BlogCategory, Career, ContactMessage, Course,
                     Event, ExamRoutine, GalleryAlbum, GalleryImage, HeroImage, Notice,
                     Post, ResultBatch, SiteConfig, Staff, StudentResult, Testimonial)

# ==========================================
# UTILITY FUNCTIONS
# ==========================================

def get_site_config():
    """Get site configuration"""
    return SiteConfig.objects.first() or SiteConfig()


def get_context(request, **kwargs):
    """Build base context with site config"""
    config = get_site_config()
    context = {
        'config': config,
        'current_url': request.build_absolute_uri(),
    }
    context.update(kwargs)
    return context


# ==========================================
# HOME & MAIN PAGES
# ==========================================

def home(request):
    """Home page with featured content"""
    config = get_site_config()
    notice = Notice.objects.filter(is_active=True).order_by("-priority", "-published_date").first()
    
    # Get hero images for slideshow
    hero_images = HeroImage.objects.filter(is_active=True).order_by('order')
    
    # Get gallery images for slider (Optimized logic to avoid ORDER BY RAND)
    gallery_qs = list(GalleryImage.objects.select_related('album').filter(
        album__is_active=True
    ).order_by('-id')[:100])  # Get recent 100 images
    gallery_images = random.sample(gallery_qs, min(len(gallery_qs), 20))
    
    featured_posts = Post.objects.filter(
        is_published=True, featured=True
    ).select_related('category').prefetch_related('tags').order_by("-published_date")[:3]
    
    latest_posts = Post.objects.filter(
        is_published=True
    ).select_related('category').prefetch_related('tags').order_by("-published_date")[:6]
    
    upcoming_events = Event.objects.filter(
        is_active=True, start_date__gte=timezone.now()
    ).order_by("start_date")[:3]
    
    # Get testimonials with Nepali-sounding names (Optimized logic)
    testimonial_qs = list(Testimonial.objects.filter(
        is_active=True, featured=True
    ).order_by('-id')[:20])
    testimonials = random.sample(testimonial_qs, min(len(testimonial_qs), 3))
    
    context = get_context(
        request,
        notice=notice,
        hero_images=hero_images,
        featured_posts=featured_posts,
        gallery_images=gallery_images,
        latest_posts=latest_posts,
        upcoming_events=upcoming_events,
        testimonials=testimonials,
        page_title="AVN - Adarsh Vidya Niketan | Excellence in Education - Mahendranagar, Nepal",
        meta_description="Welcome to AVN - Adarsh Vidya Niketan Higher Secondary School, Mahendranagar, Nepal. Excellence in Education with world-class facilities and holistic development.",
    )
    return render(request, "cms/index.html", context)


def about(request):
    """About page"""
    config = get_site_config()
    staff = Staff.objects.filter(is_active=True).order_by('order', 'first_name')[:12]
    stats = {
        'students': '2500+',
        'faculty': '150+',
        'experience': '25+',
        'success_rate': '95%',
    }
    
    context = get_context(
        request,
        page_title="About AVN - Adarsh Vidya Niketan | Mahendranagar, Nepal",
        meta_description="Learn about AVN - Adarsh Vidya Niketan's mission, vision, and values. Excellence in education in Mahendranagar, Nepal.",
        config=config,
        staff=staff,
        stats=stats,
    )
    return render(request, "cms/about.html", context)


def contact(request):
    """Contact page"""
    config = get_site_config()
    context = get_context(
        request,
        page_title="Contact Us - AVN - Adarsh Vidya Niketan",
        meta_description=f"Get in touch with AVN - Adarsh Vidya Niketan. Visit us in Mahendranagar, Nepal or send a message. Email: {config.email}, Phone: {config.phone}",
    )
    return render(request, "cms/contact.html", context)


@require_http_methods(["POST"])
def submit_contact(request):
    """Handle contact form submission"""
    name = request.POST.get('name', '').strip()
    email = request.POST.get('email', '').strip()
    phone = request.POST.get('phone', '').strip()
    subject = request.POST.get('subject', '').strip()
    message = request.POST.get('message', '').strip()
    
    if not all([name, email, subject, message]):
        messages.error(request, "Please fill in all required fields.")
        return redirect('contact')
    
    try:
        # Save to database
        ContactMessage.objects.create(
            name=name,
            email=email,
            phone=phone,
            subject=subject,
            message=message,
        )
        
        # Send email notification
        config = get_site_config()
        if config.email:
            try:
                send_mail(
                    f"New Contact Form: {subject}",
                    f"From: {name} ({email})\nPhone: {phone}\n\n{message}",
                    settings.DEFAULT_FROM_EMAIL,
                    [config.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Email error: {e}")
        
        messages.success(request, "Thank you! Your message has been sent successfully. We will get back to you soon.")
    except Exception as e:
        messages.error(request, "Oops! Something went wrong while sending your message. Please check your information and try again later.")
    
    return redirect('contact')


# ==========================================
# BLOG FUNCTIONALITY
# ==========================================

def blog_index(request):
    """Blog posts listing"""
    posts = Post.objects.filter(is_published=True).select_related('category').prefetch_related('tags').order_by("-published_date")
    categories = BlogCategory.objects.all()
    latest_posts = Post.objects.filter(is_published=True).select_related('category').prefetch_related('tags').order_by("-published_date")[:5]  # ADD THIS LINE
    
    # Pagination
    page = request.GET.get('page', 1)
    from django.core.paginator import Paginator
    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(page)
    
    context = get_context(
        request,
        page_title="Blog - AVN - Adarsh Vidya Niketan",
        meta_description="Read the latest news, articles, and updates from AVN - Adarsh Vidya Niketan Higher Secondary School, Mahendranagar, Nepal.",
        page_obj=page_obj,
        posts=page_obj,
        categories=categories,
        latest_posts=latest_posts,  
    )
    return render(request, "cms/blog_index.html", context)


def post_detail(request, post_slug):
    """Single blog post - Fixed to handle non-existent posts"""
    try:
        # Optimization: use prefetch_related for tags
        post = get_object_or_404(Post.objects.select_related('category').prefetch_related('tags'), slug=post_slug, is_published=True)
        
        # Increment views
        post.views += 1
        post.save(update_fields=['views'])
        
        # Related posts
        related_posts = Post.objects.filter(
            is_published=True
        ).select_related('category').prefetch_related('tags').exclude(pk=post.pk)[:3]
        
        if post.category:
            related_posts = Post.objects.filter(
                is_published=True, category=post.category
            ).select_related('category').prefetch_related('tags').exclude(pk=post.pk)[:3]
        
        context = get_context(
            request,
            post=post,
            related_posts=related_posts,
            page_title=post.meta_title or f"{post.title} - AVN Blog",
            meta_description=post.meta_description or post.excerpt or post.title,
        )
        return render(request, "cms/post_detail.html", context)
    except Exception as e:
        messages.error(request, "The blog post you're looking for doesn't exist or has been removed.")
        return redirect('blog_index')


def blog_by_category(request, category_slug):
    """Blog posts by category"""
    category = get_object_or_404(BlogCategory, slug=category_slug)
    posts = Post.objects.filter(
        is_published=True, category=category
    ).select_related('category').prefetch_related('tags').order_by("-published_date")
    
    context = get_context(
        request,
        category=category,
        posts=posts,
        page_title=f"{category.name} - AVN Blog",
        meta_description=category.description or f"Read articles about {category.name}",
    )
    return render(request, "cms/blog_category.html", context)


# ==========================================
# COURSES
# ==========================================

from django.db.models import Case, When, IntegerField

def courses(request):
    """All courses - Ordered by LEVEL_CHOICES defined in models"""
    # Create dynamic ordering based on Course.LEVEL_CHOICES
    level_whens = [When(level=level[0], then=idx) for idx, level in enumerate(Course.LEVEL_CHOICES)]
    courses = Course.objects.filter(is_active=True).select_related('teacher').annotate(
        level_order=Case(*level_whens, default=len(Course.LEVEL_CHOICES), output_field=IntegerField())
    ).order_by('level_order', 'name')
    
    levels = Course.objects.filter(is_active=True).values_list('level', flat=True).distinct()
    level_cards = AcademicLevelCard.objects.filter(is_active=True).order_by('order')
    
    context = get_context(
        request,
        courses=courses,
        levels=levels,
        level_cards=level_cards,
        page_title="Courses - AVN - Adarsh Vidya Niketan",
        meta_description="Explore our comprehensive course offerings across all levels at AVN - Adarsh Vidya Niketan, Mahendranagar, Nepal.",
    )
    return render(request, "cms/courses.html", context)


def course_detail(request, course_slug):
    """Single course details"""
    course = get_object_or_404(Course, slug=course_slug, is_active=True)
    related_courses = Course.objects.filter(
        is_active=True, level=course.level
    ).exclude(pk=course.pk)[:3]
    
    context = get_context(
        request,
        course=course,
        related_courses=related_courses,
        page_title=f"{course.name} - AVN Courses",
        meta_description=course.meta_description or course.description[:160] if course.description else course.name,
    )
    return render(request, "cms/course_detail.html", context)


# ==========================================
# STAFF - FIXED
# ==========================================

def staff_list(request):
    """All staff members - Separated cleanly into school_staff and plus2_staff"""
    all_staff = Staff.objects.filter(is_active=True).order_by('order', 'first_name')
    if not all_staff.exists():
        all_staff = Staff.objects.all().order_by('order', 'first_name')
        
    school_staff = [s for s in all_staff if s.category not in ['plus_2', 'higher_secondary']]
    plus2_staff = [s for s in all_staff if s.category in ['plus_2', 'higher_secondary']]
    
    context = get_context(
        request,
        staff=all_staff,
        school_staff=school_staff,
        plus2_staff=plus2_staff,
        page_title="Teams & Faculty - AVN - Adarsh Vidya Niketan",
        meta_description="Meet our experienced educators, subject specialists, and supportive staff at AVN.",
    )
    return render(request, "cms/staff_list.html", context)


def staff_detail(request, staff_slug):
    """Single staff member - Fixed to use proper slug or ID"""
    try:
        # Try to get by ID if slug contains dash
        if '-' in staff_slug:
            staff_id = staff_slug.split('-')[-1]
            staff_member = get_object_or_404(Staff, id=staff_id, is_active=True)
        else:
            # Try to get by slug if it exists
            staff_member = get_object_or_404(Staff, id=staff_slug, is_active=True)
        
        context = get_context(
            request,
            staff=staff_member,
            page_title=f"{staff_member.first_name} {staff_member.last_name} - AVN Staff",
            meta_description=staff_member.bio[:160] if staff_member.bio else f"{staff_member.first_name} {staff_member.last_name}, {staff_member.get_designation_display()} at AVN",
        )
        return render(request, "cms/staff_detail.html", context)
    except Exception as e:
        messages.error(request, "Staff member not found.")
        return redirect('staff_list')


# ==========================================
# GALLERY
# ==========================================

def gallery_albums(request):
    """Gallery albums listing"""
    albums = GalleryAlbum.objects.filter(is_active=True).order_by("-event_date")
    
    context = get_context(
        request,
        albums=albums,
        page_title="Gallery - AVN - Adarsh Vidya Niketan",
        meta_description="View our photo galleries and memories from AVN - Adarsh Vidya Niketan, Mahendranagar, Nepal.",
    )
    return render(request, "cms/gallery.html", context)


def gallery_detail(request, album_slug):
    """Single gallery album with photos"""
    album = get_object_or_404(GalleryAlbum, slug=album_slug, is_active=True)
    images = GalleryImage.objects.filter(album=album).order_by('order')
    
    context = get_context(
        request,
        album=album,
        images=images,
        page_title=f"{album.title} - Gallery",
        meta_description=album.description or f"View photos from {album.title}",
    )
    return render(request, "cms/gallery_detail.html", context)


# ==========================================
# EVENTS
# ==========================================

def event_list(request):
    """All events"""
    now = timezone.now().date()
    # Upcoming: Starts today/future OR Ends today/future
    upcoming = Event.objects.filter(
        Q(start_date__date__gte=now) | Q(end_date__date__gte=now),
        is_active=True
    ).order_by("start_date")
    
    # Past: Ends before today OR (No end date AND Starts before today)
    past = Event.objects.filter(
        Q(end_date__date__lt=now) | (Q(end_date__isnull=True) & Q(start_date__date__lt=now)),
        is_active=True
    ).order_by("-start_date")
    
    context = get_context(
        request,
        upcoming_events=upcoming[:10],
        past_events=past[:10],
        page_title="Events - AVN - Adarsh Vidya Niketan",
        meta_description="Explore upcoming events and activities at AVN - Adarsh Vidya Niketan, Mahendranagar, Nepal.",
    )
    return render(request, "cms/events.html", context)


def event_detail(request, event_slug):
    """Single event"""
    event = get_object_or_404(Event, slug=event_slug, is_active=True)
    related_events = Event.objects.filter(
        is_active=True, event_type=event.event_type
    ).exclude(pk=event.pk)[:3]
    
    context = get_context(
        request,
        event=event,
        related_events=related_events,
        page_title=f"{event.title} - AVN Events",
        meta_description=event.description[:160] if event.description else event.title,
    )
    return render(request, "cms/event_detail.html", context)


def event_calendar(request):
    """Event calendar view"""
    events = Event.objects.filter(is_active=True).order_by("start_date")
    
    context = get_context(
        request,
        events=events,
        page_title="Event Calendar - AVN - Adarsh Vidya Niketan",
        meta_description="View all school events in calendar format at AVN - Adarsh Vidya Niketan.",
    )
    return render(request, "cms/event_calendar.html", context)


# ==========================================
# ADMISSIONS - FIXED
# ==========================================

def admissions(request):
    """Admissions information page - Fixed"""
    config = get_site_config()
    context = get_context(
        request,
        page_title="Admissions - AVN - Adarsh Vidya Niketan",
        meta_description="Apply to AVN - Adarsh Vidya Niketan and begin your educational journey. Admissions open for all grades in Mahendranagar, Nepal.",
    )
    return render(request, "cms/admissions.html", context)


def admission_form(request):
    """Admission application form - Fixed"""
    context = get_context(
        request,
        page_title="Apply Now - AVN - Adarsh Vidya Niketan",
        meta_description="Submit your admission application to AVN - Adarsh Vidya Niketan, Mahendranagar, Nepal.",
    )
    return render(request, "cms/admission_form.html", context)


@require_http_methods(["POST"])
def submit_admission(request):
    """Handle admission form submission - Fixed"""
    try:
        # Validate required fields
        required_fields = ['first_name', 'last_name', 'email', 'phone', 'applying_for_grade']
        for field in required_fields:
            if not request.POST.get(field, '').strip():
                return JsonResponse({
                    'status': 'error', 
                    'message': f'Please fill in the {field.replace("_", " ")} field.'
                }, status=400)
        
        admission = AdmissionForm.objects.create(
            first_name=request.POST.get('first_name', '').strip(),
            last_name=request.POST.get('last_name', '').strip(),
            date_of_birth=request.POST.get('date_of_birth') or None,
            email=request.POST.get('email', '').strip(),
            phone=request.POST.get('phone', '').strip(),
            current_school=request.POST.get('current_school', '').strip(),
            current_grade=request.POST.get('current_grade', '').strip(),
            applying_for_grade=request.POST.get('applying_for_grade', '').strip(),
            parent_name=request.POST.get('parent_name', '').strip(),
            parent_phone=request.POST.get('parent_phone', '').strip(),
            parent_email=request.POST.get('parent_email', '').strip(),
            parent_occupation=request.POST.get('parent_occupation', '').strip(),
            message=request.POST.get('message', '').strip(),
        )
        
        # Send email notification
        config = get_site_config()
        if config.email:
            try:
                send_mail(
                    f"New Admission Application: {admission.first_name} {admission.last_name}",
                    f"New admission application received.\n\n"
                    f"Name: {admission.first_name} {admission.last_name}\n"
                    f"Email: {admission.email}\n"
                    f"Phone: {admission.phone}\n"
                    f"Applying for: Grade {admission.applying_for_grade}\n"
                    f"Parent: {admission.parent_name}\n"
                    f"Parent Contact: {admission.parent_phone}",
                    settings.DEFAULT_FROM_EMAIL,
                    [config.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Email error: {e}")
        
        messages.success(request, "Your application has been submitted successfully! We'll contact you soon.")
        return JsonResponse({'status': 'success', 'message': 'Success! Your application has been received. We will contact you soon.'})
    except Exception as e:
        # Don't show technical error to normal users
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Admission submission error: {str(e)}")
        
        return JsonResponse({
            'status': 'error', 
            'message': 'Unable to submit application at this moment. Please ensure all fields are correct or try later.'
        }, status=400)


# ==========================================
# FAQ
# ==========================================

def faq_page(request):
    """FAQ page"""
    faqs = FAQ.objects.filter(is_active=True).order_by('category', 'order')
    categories = FAQ.objects.filter(is_active=True).values_list('category', flat=True).distinct()
    
    context = get_context(
        request,
        faqs=faqs,
        categories=categories,
        page_title="FAQ - AVN - Adarsh Vidya Niketan",
        meta_description="Find answers to frequently asked questions about AVN - Adarsh Vidya Niketan, Mahendranagar, Nepal.",
    )
    return render(request, "cms/faq.html", context)
    
    
def careers(request):
    """Careers / Job Openings page"""
    careers = Career.objects.filter(is_published=True).order_by("-created_at")
    
    context = get_context(
        request,
        careers=careers,
        page_title="Careers - AVN - Adarsh Vidya Niketan",
        meta_description="Join our team at AVN - Adarsh Vidya Niketan. Explore exciting career opportunities and job openings in Mahendranagar, Nepal.",
    )
    return render(request, "cms/careers.html", context)


def career_detail(request, slug):
    """View job details and apply"""
    career = get_object_or_404(Career, slug=slug, is_published=True)
    
    context = get_context(
        request,
        career=career,
        page_title=f"{career.title} - Careers at AVN",
        meta_description=f"Apply for {career.title} position at Adarsh Vidya Niketan.",
    )
    return render(request, "cms/career_detail.html", context)


@require_http_methods(["POST"])
def submit_application(request):
    """Handle job application submission"""
    from .models import JobApplication
    
    career_id = request.POST.get('job_id')
    career = get_object_or_404(Career, id=career_id)
    
    try:
        application = JobApplication.objects.create(
            job=career,
            full_name=request.POST.get('full_name'),
            email=request.POST.get('email'),
            phone=request.POST.get('phone'),
            resume=request.FILES.get('resume'),
            cover_letter=request.POST.get('cover_letter', ''),
        )
        
        messages.success(request, f"Thank you! Your application for {career.title} has been received.")
        return redirect('careers')
        
    except Exception as e:
        messages.error(request, "Something went wrong while uploading your application. Please ensure your resume file is in PDF or Word format and try again.")
        return redirect('career_detail', slug=career.slug)


# ==========================================
# SEO & UTILITIES
# ==========================================

def sitemap(request):
    """Generate sitemap.xml"""
    posts = Post.objects.filter(is_published=True)
    courses = Course.objects.filter(is_active=True)
    events = Event.objects.filter(is_active=True)
    careers = Career.objects.filter(is_published=True)
    
    sitemap_data = {
        'posts': posts,
        'courses': courses,
        'events': events,
        'careers': careers,
    }
    
    return render(request, 'cms/sitemap.xml', sitemap_data, content_type='application/xml')


def robots(request):
    """Generate robots.txt"""
    return render(request, 'cms/robots.txt', content_type='text/plain')


def search(request):
    """Search functionality"""
    query = request.GET.get('q', '').strip()
    
    if len(query) < 2:
        context = get_context(request, query=query, results={})
        return render(request, 'cms/search.html', context)
    
    results = {
        'posts': Post.objects.filter(
            Q(title__icontains=query) | Q(content__icontains=query),
            is_published=True
        )[:5],
        'courses': Course.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query),
            is_active=True
        )[:5],
        'events': Event.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query),
            is_active=True
        )[:5],
        'careers': Career.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query),
            is_published=True
        )[:5],
        'staff': Staff.objects.filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query) | Q(bio__icontains=query),
            is_active=True
        )[:5],
    }
    
    context = get_context(
        request,
        query=query,
        results=results,
        page_title=f"Search Results for '{query}' - AVN",   
        meta_description=f"Search results for {query} at AVN - Adarsh Vidya Niketan",
    )
    return render(request, 'cms/search.html', context)


@require_http_methods(["POST"])
def subscribe_newsletter(request):
    """Handle newsletter subscription"""
    from .models import Newsletter
    
    email = request.POST.get('email', '').strip()
    
    if not email:
        messages.error(request, "Please enter a valid email.")
        return redirect(request.META.get('HTTP_REFERER', 'blog_index'))
    
    try:
        obj, created = Newsletter.objects.get_or_create(email=email)
        if created:
            messages.success(request, "Thank you for subscribing!")
        else:
            messages.info(request, "You are already subscribed.")
    except Exception as e:
        messages.error(request, "Error subscribing. Please try again.")
    
    return redirect(request.META.get('HTTP_REFERER', 'blog_index'))

def notice_detail(request, slug):
    """View for a single notice detail"""
    notice = get_object_or_404(
        Notice, 
        slug=slug, 
        is_active=True
    )
    
    context = get_context(
        request,
        notice=notice,
        page_title=f"{notice.title} - Notices",
        meta_description=f"Read full notice: {notice.title}",
    )
    return render(request, "cms/notice_detail.html", context)


def privacy_policy(request):
    """Privacy Policy page"""
    context = get_context(
        request,
        page_title="Privacy Policy - AVN Adarsh Vidya Niketan",
        meta_description="Read the Privacy Policy of AVN - Adarsh Vidya Niketan. We are committed to protecting your personal data.",
    )
    return render(request, "cms/privacy.html", context)


def terms_of_service(request):
    """Terms of Service page"""
    context = get_context(
        request,
        page_title="Terms of Service - AVN Adarsh Vidya Niketan",
        meta_description="Read the Terms of Service for AVN - Adarsh Vidya Niketan. Please read carefully before using our services.",
    )
    return render(request, "cms/terms.html", context)


def error_404(request, exception=None):
    """Custom 404 error page"""
    context = get_context(
        request,
        page_title="404 - Page Not Found | AVN",
        meta_description="The page you are looking for might have been removed or is temporarily unavailable.",
    )
    return render(request, "cms/404.html", context, status=404)


# ==========================================
# ACADEMICS (Routines & Results)
# ==========================================

def exam_routines_list(request):
    """List of exam routines - Ordered by level hierarchy"""
    routines = ExamRoutine.objects.filter(is_published=True).annotate(
        level_order=Case(
            When(level='ece', then=0),
            When(level='primary', then=1),
            When(level='lower_secondary', then=2),
            When(level='secondary', then=3),
            When(level='higher_secondary', then=4),
            default=5,
            output_field=IntegerField(),
        )
    ).order_by('level_order', '-published_date')
    
    context = get_context(
        request,
        routines=routines,
        page_title="Exam Routines - AVN",
        meta_description="Download exam routines and schedules for upcoming examinations at Adarsh Vidya Niketan."
    )
    return render(request, "cms/exam_routines.html", context)


def results_index(request):
    """List of result batches"""
    batches = ResultBatch.objects.filter(is_published=True)
    
    context = get_context(
        request,
        batches=batches,
        page_title="Exam Results - AVN",
        meta_description="Check your exam results online. Select your exam batch to view results."
    )
    return render(request, "cms/results_index.html", context)


def result_search(request, slug):
    """Search for result in a specific batch"""
    batch = get_object_or_404(ResultBatch, slug=slug, is_published=True)
    student_result = None
    error = None
    
    if request.method == "POST":
        roll_number = request.POST.get("roll_number", "").strip()
        student_name = request.POST.get("student_name", "").strip()
        dob_input = request.POST.get("dob", "").strip()
        
        if roll_number:
            candidates = StudentResult.objects.filter(batch=batch)
            result = candidates.filter(roll_number__iexact=roll_number).first()
            
            if not result and roll_number.isdigit():
                num_val = str(int(roll_number))
                for r in candidates:
                    if r.roll_number.isdigit() and str(int(r.roll_number)) == num_val:
                        result = r
                        break

            if result:
                if student_name:
                    # Completely case-insensitive & space-flexible matching
                    input_words = [w.lower() for w in student_name.strip().split()]
                    result_words = [w.lower() for w in result.name.strip().split()]
                    
                    input_name_clean = "".join(input_words)
                    result_name_clean = "".join(result_words)
                    
                    word_match = any(word in result_name_clean for word in input_words if len(word) > 1)
                    
                    if (not input_words or 
                        input_name_clean in result_name_clean or 
                        result_name_clean in input_name_clean or 
                        word_match):
                        student_result = result
                    else:
                        error = f"Verification failed. Name '{student_name}' does not match Roll No/S.N. {roll_number}."
                elif dob_input and result.dob:
                    if str(result.dob) == dob_input:
                        student_result = result
                    else:
                        error = "Invalid Date of Birth. Please check and try again."
                else:
                    student_result = result
            else:
                error = f"Result not found for Roll Number / S.N. '{roll_number}' in {batch.title}."
        else:
            error = "Please enter your Roll Number / S.N."
    
    context = get_context(
        request,
        batch=batch,
        student_result=student_result,
        error=error,
        page_title=f"Results: {batch.title} - AVN",
        meta_description=f"View results for {batch.title}."
    )
    return render(request, "cms/result_search.html", context)


# ==========================================
# PUSH NOTIFICATIONS API
# ==========================================

import json
import os


@csrf_exempt
@require_http_methods(["POST"])
def subscribe_push(request):
    """Subscribe to push notifications"""
    from .models import PushSubscription
    
    try:
        data = json.loads(request.body)
        
        endpoint = data.get('endpoint')
        keys = data.get('keys', {})
        p256dh = keys.get('p256dh')
        auth = keys.get('auth')
        
        if not all([endpoint, p256dh, auth]):
            return JsonResponse({
                'status': 'error',
                'message': 'Missing required subscription data'
            }, status=400)
        
        # Create or update subscription
        subscription, created = PushSubscription.objects.update_or_create(
            endpoint=endpoint,
            defaults={
                'p256dh': p256dh,
                'auth': auth,
                'user_agent': request.META.get('HTTP_USER_AGENT', '')[:500],
                'is_active': True
            }
        )
        
        return JsonResponse({
            'status': 'success',
            'message': 'Subscription saved successfully',
            'created': created
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': 'Failed to save subscription. Please refresh the page and try again.'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def unsubscribe_push(request):
    """Unsubscribe from push notifications"""
    from .models import PushSubscription
    
    try:
        data = json.loads(request.body)
        endpoint = data.get('endpoint')
        
        if not endpoint:
            return JsonResponse({
                'status': 'error',
                'message': 'Missing endpoint'
            }, status=400)
        
        # Deactivate subscription
        deleted, _ = PushSubscription.objects.filter(endpoint=endpoint).delete()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Unsubscribed successfully',
            'deleted': deleted > 0
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': 'Failed to unsubscribe. Please try again.'
        }, status=500)


def vapid_public_key(request):
    """Return VAPID public key for push subscription"""
    from django.conf import settings
    return JsonResponse({
        'publicKey': settings.VAPID_PUBLIC_KEY
    })

def get_site_version(request):
    """
    Smart cache version - generates a hash based on file modification times.
    When ANY template or static file changes, this hash changes,
    signaling the Service Worker to update its cache.
    """
    import hashlib
    from pathlib import Path
    
    # Directories to monitor for changes
    dirs_to_check = [
        settings.BASE_DIR / 'cms' / 'templates',
        settings.BASE_DIR / 'static',
        settings.BASE_DIR / 'media',  # Media files (uploaded via admin)
    ]
    
    # Collect all modification times
    mod_times = []
    
    for dir_path in dirs_to_check:
        if dir_path.exists():
            for file_path in Path(dir_path).rglob('*'):
                if file_path.is_file():
                    mod_times.append(str(file_path.stat().st_mtime))
    
    # Also check Python files in cms app
    cms_py_dir = settings.BASE_DIR / 'cms'
    for py_file in cms_py_dir.glob('*.py'):
        mod_times.append(str(py_file.stat().st_mtime))
    
    # Create a hash from all modification times
    combined = ''.join(sorted(mod_times))
    version_hash = hashlib.md5(combined.encode()).hexdigest()[:12]
    
    return JsonResponse({
        'version': version_hash,
        'timestamp': timezone.now().isoformat()
    })
