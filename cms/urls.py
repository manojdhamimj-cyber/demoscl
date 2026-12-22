from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from cms import views
from cms.api import (AdmissionFormViewSet, ContactMessageViewSet,
                     CourseViewSet, EventViewSet, FAQViewSet, PostViewSet,
                     StaffViewSet, TestimonialViewSet)

# ==========================================
# API ROUTERS
# ==========================================

api_router = DefaultRouter()
api_router.register(r'posts', PostViewSet, basename='post')
api_router.register(r'courses', CourseViewSet, basename='course')
api_router.register(r'events', EventViewSet, basename='event')
api_router.register(r'staff', StaffViewSet, basename='staff')
api_router.register(r'faq', FAQViewSet, basename='faq')
api_router.register(r'testimonials', TestimonialViewSet, basename='testimonial')
api_router.register(r'admissions', AdmissionFormViewSet, basename='admission')
api_router.register(r'admissions_form', AdmissionFormViewSet, basename='admission_form')
api_router.register(r'contact', ContactMessageViewSet, basename='contact')

# ==========================================
# URL PATTERNS
# ==========================================

urlpatterns = [
    # Admin Panel
    path("admin/", admin.site.urls),
    
    # API Documentation
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    
    # API Routes
    path("api/", include(api_router.urls)),
    
    # Frontend Views
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("contact/submit/", views.submit_contact, name="submit_contact"),
    
    # Blog
    path("blog/", views.blog_index, name="blog_index"),
    path("blog/<slug:post_slug>/", views.post_detail, name="post_detail"),
    path("blog/category/<slug:category_slug>/", views.blog_by_category, name="blog_by_category"),
    # Courses
    path("courses/", views.courses, name="courses"),
    path("courses/<slug:course_slug>/", views.course_detail, name="course_detail"),
    
    # Staff
    path("staff/", views.staff_list, name="staff_list"),
    path("staff/<slug:staff_slug>/", views.staff_detail, name="staff_detail"),
    
    # Gallery
    path("gallery/", views.gallery_albums, name="gallery_albums"),
    path("gallery/<slug:album_slug>/", views.gallery_detail, name="gallery_detail"),
    
    # Events
    path("events/", views.event_list, name="event_list"),
    path("events/<slug:event_slug>/", views.event_detail, name="event_detail"),
    path("events/calendar/", views.event_calendar, name="event_calendar"),

    # Notices
    path("notices/<slug:slug>/", views.notice_detail, name="notice_detail"),
    
    # Admissions
    path("admissions/", views.admissions, name="admissions"),
    path("admissions/apply/", views.admission_form, name="admission_form"),
    path("admissions/submit/", views.submit_admission, name="submit_admission"),
    
    # FAQ
    path("faq/", views.faq_page, name="faq"),
    
    # Careers
    path("careers/", views.careers, name="careers"),
    
    # Static Pages
    path("privacy-policy/", TemplateView.as_view(template_name="cms/privacy.html"), name="privacy"),
    path("terms-of-service/", TemplateView.as_view(template_name="cms/terms.html"), name="terms"),
    
    
    
    # Test 404 Design (Temporary)
    path("test-404/", TemplateView.as_view(template_name="cms/404.html"), name="test_404"),
    
    # Academics (Routines & Results)
    path("academics/routines/", views.exam_routines_list, name="exam_routines_list"),
    path("academics/results/", views.results_index, name="results_index"),
    path("academics/results/<slug:slug>/", views.result_search, name="result_search"),
    
    # Sitemaps
    path("sitemap.xml", views.sitemap, name="sitemap"),
    path("robots.txt", views.robots, name="robots"),
    
    # Search (optional)
    path("search/", views.search, name="search"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Serve static files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)