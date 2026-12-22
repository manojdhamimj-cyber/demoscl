from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.shortcuts import render
from django.urls import include, path
from django.views.generic import TemplateView
from django.views.generic.base import RedirectView

from cms import views

urlpatterns = [
    # ==========================================
    # ADMIN & AUTH REDIRECTS
    # ==========================================
    path("admin/", admin.site.urls),
    path("accounts/profile/", RedirectView.as_view(url="/admin/", permanent=False)),

    
    # ==========================================
    # HOME & MAIN PAGES
    # ==========================================
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("contact/submit/", views.submit_contact, name="submit_contact"),
    
    # ==========================================
    # BLOG
    # ==========================================
    path("blog/", views.blog_index, name="blog_index"),
    path("blog/<slug:post_slug>/", views.post_detail, name="post_detail"),
    path("blog/category/<slug:category_slug>/", views.blog_by_category, name="blog_by_category"),
    path("newsletter/subscribe/", views.subscribe_newsletter, name="subscribe_newsletter"),

    
    # ==========================================
    # COURSES
    # ==========================================
    path("courses/", views.courses, name="courses"),
    path("courses/<slug:course_slug>/", views.course_detail, name="course_detail"),
    
    # ==========================================
    # STAFF
    # ==========================================
    path("staff/", views.staff_list, name="staff_list"),
    path("staff/<slug:staff_slug>/", views.staff_detail, name="staff_detail"),
    
    # ==========================================
    # GALLERY (NEW!)
    # ==========================================
    path("gallery/", views.gallery_albums, name="gallery_albums"),
    path("gallery/<slug:album_slug>/", views.gallery_detail, name="gallery_detail"),
    
    # ==========================================
    # FAQ (NEW!)
    # ==========================================
    path("faq/", views.faq_page, name="faq"),
    path("careers/", views.careers, name="careers"),
    path("careers/<slug:slug>/", views.career_detail, name="career_detail"),
    path("careers/apply/submit/", views.submit_application, name="submit_application"),
    
    # ==========================================
    # ADMISSIONS
    # ==========================================
    path("admissions/", views.admissions, name="admissions"),
    path("admissions/apply/", views.admission_form, name="admission_form"),
    path("admissions/submit/", views.submit_admission, name="submit_admission"),
    
    # ==========================================
    # STATIC PAGES (NEW!)
    # ==========================================
    path("privacy-policy/", views.privacy_policy, name="privacy"),
    path("terms-of-service/", views.terms_of_service, name="terms"),
    
    # ==========================================
    # EVENTS
    # ==========================================
    path("events/", views.event_list, name="event_list"),
    path("events/calendar/", views.event_calendar, name="event_calendar"),
    path("events/<slug:event_slug>/", views.event_detail, name="event_detail"),
    
    # ==========================================
    # NOTICES
    # ==========================================
    path("notices/<slug:slug>/", views.notice_detail, name="notice_detail"),
    path("test-404/", views.error_404, name="test_404"),
    
    # ==========================================
    # SEARCH & SEO
    # ==========================================
    path("search/", views.search, name="search"),
    path("sitemap.xml", views.sitemap, name="sitemap"),
    path("robots.txt", views.robots, name="robots"),
    
    # ==========================================
    # ACADEMICS
    # ==========================================
    path("academics/routines/", views.exam_routines_list, name="exam_routines_list"),
    path("academics/results/", views.results_index, name="results_index"),
    path("academics/results/<slug:slug>/", views.result_search, name="result_search"),

    # ==========================================
    # PUSH NOTIFICATIONS API
    # ==========================================
    path("api/push/subscribe/", views.subscribe_push, name="push_subscribe"),
    path("api/push/unsubscribe/", views.unsubscribe_push, name="push_unsubscribe"),  
    path("api/push/vapid-key/", views.vapid_public_key, name="vapid_key"),
    path("api/site-version/", views.get_site_version, name="site_version"),

    # ==========================================
    # FAVICON
    # ==========================================
    # ==========================================
    # FAVICON & PWA
    # ==========================================
    path("favicon.ico", RedirectView.as_view(url=settings.STATIC_URL + "favicon.ico", permanent=True)),
    path("sw.js", TemplateView.as_view(template_name="sw.js", content_type="application/javascript")),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Serve static files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    

# 404 Handler
handler404 = 'cms.views.error_404'