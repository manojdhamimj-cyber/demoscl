import csv
import os
from datetime import datetime

from django.conf import settings
from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.widgets import UnfoldAdminDateWidget, UnfoldAdminTimeWidget, UnfoldAdminSplitDateTimeWidget
from django.db import models
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import path, reverse, reverse_lazy
from django.utils.html import format_html
from django.utils.text import slugify

from import_export import resources, widgets
from import_export.fields import Field

try:
    # Try to use Unfold's styled version
    from unfold.contrib.import_export.admin import ExportMixin, ImportExportModelAdmin, ImportMixin
except ImportError:
    # Fallback to standard version if Unfold's contrib is missing
    from import_export.admin import ExportMixin, ImportMixin
    # Create a dummy ImportExportModelAdmin that won't be used if contrib is missing
    ImportExportModelAdmin = object 

from .models import (AcademicLevelCard, FAQ, AdmissionForm, BlogCategory, Career, ContactMessage, Course,
                     Event, ExamRoutine, GalleryAlbum, GalleryImage, HeroImage, JobApplication, MediaAsset, Newsletter,
                     Notice, NotificationLog, Post, PushSubscription, ResultBatch, SEOMetaTags, SiteConfig, Staff, StudentResult, Testimonial)

try:
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


# ==========================================
# UNFOLD CALLBACK FUNCTIONS
# ==========================================

def environment_callback(request):
    """
    Callback for environment indicator in admin header.
    Shows different colors for Local/Testing vs Production.
    """
    if settings.DEBUG:
        return ["Local/Testing", "warning"]  # Yellow/orange warning color
    else:
        return ["Production", "success"]  # Green success color


def dashboard_callback(request, context):
    """
    Callback for custom dashboard with school statistics.
    """
    from django.db.models import Count, Q
    from datetime import timedelta
    from django.utils import timezone
    
    # Get stats
    context.update({
        # Content stats
        "total_posts": Post.objects.filter(is_published=True).count(),
        "total_notices": Notice.objects.filter(is_active=True).count(),
        "total_events": Event.objects.filter(is_active=True).count(),
        "total_staff": Staff.objects.filter(is_active=True).count(),
        "total_courses": Course.objects.filter(is_active=True).count(),
        "total_albums": GalleryAlbum.objects.filter(is_active=True).count(),
        "total_careers": Career.objects.filter(is_published=True).count(),
        
        # Engagement stats
        "pending_admissions": AdmissionForm.objects.filter(status="pending").count(),
        "unread_messages": ContactMessage.objects.filter(is_read=False).count(),
        "newsletter_subscribers": Newsletter.objects.filter(is_active=True).count(),
        
        # Recent items
        "recent_admissions": AdmissionForm.objects.order_by("-submitted_at")[:5],
        "recent_messages": ContactMessage.objects.order_by("-submitted_at")[:5],
        
        # Environment info
        "is_debug": settings.DEBUG,
        "environment": "Local/Testing" if settings.DEBUG else "Production",
    })
    
    return context

class ReadOnlyAdmin(ModelAdmin):
    """Base admin for read-only models"""
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    


# ==========================================
# SITE CONFIGURATION
# ==========================================

@admin.register(SiteConfig)
class SiteConfigAdmin(ModelAdmin):
    fieldsets = (
        ('School Information', {
            'fields': ('school_name', 'school_logo', 'logo_preview', 'principal_image', 'principal_image_preview', 'principal_message', 'mission', 'vision')
        }),
        ('Primary Location (Grades 1-10)', {
            'fields': ('location_1_name', 'email', 'phone', 'address', 'facebook_url', 'twitter_url', 'instagram_url', 'youtube_url')
        }),
        ('Secondary Location (Grades 11-12)', {
            'fields': ('location_2_name', 'email_2', 'phone_2', 'address_2', 'facebook_url_2', 'twitter_url_2', 'instagram_url_2', 'youtube_url_2')
        }),
        ('Branding & Misc', {
            'fields': ('whatsapp_number',)
        }),
        ('SEO', {
            'fields': ('meta_description', 'meta_keywords', 'google_analytics_id')
        }),
    )
    readonly_fields = ("logo_preview", "principal_image_preview")

    def logo_preview(self, obj):
        if obj.school_logo:
             return format_html(
                '<div class="field-image-preview" style="background: #f0f0f0;">'
                '<img src="{}" style="max-height: 150px;" />'
                '</div>',
                obj.school_logo.url
            )
        return ""
    logo_preview.short_description = "Logo Preview"

    def principal_image_preview(self, obj):
        if obj.principal_image:
             return format_html(
                '<div class="field-image-preview" style="background: #f0f0f0;">'
                '<img src="{}" style="max-height: 150px;" />'
                '</div>',
                obj.principal_image.url
            )
        return ""
    principal_image_preview.short_description = "Principal Image Preview"
    
    def has_add_permission(self, request):
        return not SiteConfig.objects.exists()


# ==========================================
# HERO IMAGES
# ==========================================

@admin.register(HeroImage)
class HeroImageAdmin(ModelAdmin):
    list_display = ['title', 'image_preview_small', 'order', 'is_active', 'created_at']
    list_editable = ['order', 'is_active']
    list_filter = ['is_active']
    search_fields = ['title']
    actions = ['delete_selected']  # Ensure delete action is available
    
    fields = ['title', 'image', 'image_preview', 'order', 'is_active']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
             return format_html(
                '<div class="field-image-preview">'
                '<img src="{}" style="max-height: 200px;" />'
                '</div>',
                obj.image.url
            )
        return ""
    image_preview.short_description = "Preview"

    def image_preview_small(self, obj):
        if obj.image:
             return format_html(
                '<img src="{}" style="max-height: 50px; border-radius: 4px;" />',
                obj.image.url
            )
        return ""
    image_preview_small.short_description = "Image"
    
    def delete_model(self, request, obj):
        """Delete the image file when deleting the object"""
        if obj.image:
            obj.image.delete(save=False)
        super().delete_model(request, obj)
    
    def delete_queryset(self, request, queryset):
        """Delete image files when bulk deleting"""
        for obj in queryset:
            if obj.image:
                obj.image.delete(save=False)
        super().delete_queryset(request, queryset)


# ==========================================
# NOTICES
# ==========================================

@admin.register(Notice)
class NoticeAdmin(ModelAdmin):
    list_display = ("title_display", "priority_badge", "is_active_badge", "valid_until", "published_date")
    list_filter = ("priority", "is_active", "published_date")
    search_fields = ("title", "message")
    prepopulated_fields = {"slug": ("title",)}
    
    fieldsets = (
        ("Notice Content", {
            "fields": ("title", "slug", "message", "image", "image_preview")
        }),
        ("Status", {
            "fields": ("is_active", "priority", "published_date", "valid_until")
        }),
    )
    readonly_fields = ("image_preview",)

    def image_preview(self, obj):
        if obj.image:
             return format_html(
                '<div class="field-image-preview">'
                '<img src="{}" style="max-height: 150px;" />'
                '</div>',
                obj.image.url
            )
        return ""
    image_preview.short_description = "Image Preview"
    
    def title_display(self, obj):
        return obj.title if len(obj.title) <= 50 else obj.title[:47] + "..."
    title_display.short_description = "Title"
    
    def is_active_badge(self, obj):
        color = "#28a745" if obj.is_active else "#dc3545"
        text = "Active" if obj.is_active else "Inactive"
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color, text
        )
    is_active_badge.short_description = "Status"
    
    def priority_badge(self, obj):
        colors = {3: "#dc3545", 2: "#ffc107", 1: "#17a2b8"}
        text = obj.get_priority_display()
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.priority, "#6c757d"), text
        )
    priority_badge.short_description = "Priority"


# ==========================================
# BLOG MANAGEMENT
# ==========================================

@admin.register(BlogCategory)
class BlogCategoryAdmin(ModelAdmin):
    list_display = ("name", "post_count")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    
    def post_count(self, obj):
        count = obj.post_set.count()
        return format_html(
            '<span style="background-color: #007bff; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            count
        )
    post_count.short_description = "Posts"


@admin.register(Post)
class PostAdmin(ModelAdmin):
    list_display = ("title_display", "author", "category", "status_badge", "views", "published_date")
    list_filter = ("is_published", "featured", "category", "published_date")
    search_fields = ("title", "content", "excerpt")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("views", "created_at", "updated_at", "image_preview")
    
    fieldsets = (
        ("Content", {
            "fields": ("title", "slug", "author", "category", "tags", "featured_image", "image_preview", "excerpt", "content")
        }),
        ("Publishing", {
            "fields": ("is_published", "published_date", "featured")
        }),
        ("SEO", {
            "fields": ("meta_title", "meta_description", "meta_keywords"),
            "classes": ("collapse",)
        }),
        ("Analytics", {
            "fields": ("views", "created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )
    
    def image_preview(self, obj):
        if obj.featured_image:
             return format_html(
                '<div class="field-image-preview">'
                '<img src="{}" style="max-height: 150px;" />'
                '</div>',
                obj.featured_image.url
            )
        return ""
    image_preview.short_description = "Featured Image Preview"
    
    def title_display(self, obj):
        return obj.title if len(obj.title) <= 50 else obj.title[:47] + "..."
    title_display.short_description = "Title"
    
    def status_badge(self, obj):
        color = "#28a745" if obj.is_published else "#dc3545"
        text = "Published" if obj.is_published else "Draft"
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color, text
        )
    status_badge.short_description = "Status"


# ==========================================
# IMPORT/EXPORT RESOURCES
# ==========================================

class StaffResource(resources.ModelResource):
    """Resource for importing/exporting staff data with better cleanup"""
    full_name = Field(column_name='full_name', readonly=True)

    class Meta:
        model = Staff
        # Exclude ID for new imports so it auto-increments
        exclude = ('id', 'created_at', 'updated_at')
        fields = (
            'full_name', 'first_name', 'last_name', 'designation', 'category', 'order', 'department', 
            'email', 'phone', 'qualification', 'experience_years', 'is_active'
        )
        export_order = fields

    def before_import_row(self, row, **kwargs):
        """Clean up data before it enters the database"""
        # Convert 'Teacher' or 'TEACHER' to 'teacher' automatically
        if 'designation' in row and row['designation']:
            designation = str(row['designation']).strip().lower().replace(' ', '_')
            if 'managing' in designation and 'director' in designation:
                designation = 'md'
            row['designation'] = designation
        
        # Ensure is_active is boolean if user typed 'yes' or '1'
        if 'is_active' in row:
            val = str(row['is_active']).lower()
            row['is_active'] = val in ['true', '1', 'yes', 'y', 'active']

    def dehydrate_full_name(self, staff):
        return f"{staff.first_name} {staff.last_name}"

class CourseResource(resources.ModelResource):
    """Resource for importing/exporting course data"""
    class Meta:
        model = Course
        fields = ('id', 'name', 'code', 'level', 'teacher', 'is_active')
        export_order = fields


# ==========================================

@admin.register(Staff)
class StaffAdmin(ImportMixin, ExportMixin, ModelAdmin):
    resource_class = StaffResource
    list_display = ("name_display", "designation", "category", "order", "is_active")
    list_editable = ("order",)
    list_filter = ("category", "designation", "is_active")
    search_fields = ("first_name", "last_name", "email", "department")
    
    fieldsets = (
        ("Personal Information", {
            "fields": ("first_name", "last_name", "photo", "photo_preview")
        }),
        ("Job Details", {
            "fields": ("designation", "category", "order", "department", "qualification", "experience_years")
        }),
        ("Contact Information", {
            "fields": ("email", "phone")
        }),
        ("Biography & Social", {
            "fields": ("bio", "social_facebook", "social_twitter", "social_linkedin"),
            "classes": ("collapse",)
        }),
        ("Status", {
            "fields": ("is_active",)
        }),
    )
    readonly_fields = ("created_at", "updated_at", "photo_preview")
    
    def photo_preview(self, obj):
        if obj.photo:
             return format_html(
                '<div class="field-image-preview">'
                '<img src="{}" style="max-height: 150px; border-radius: 50%;" />'
                '</div>',
                obj.photo.url
            )
        return ""
    photo_preview.short_description = "Photo Preview"
    
    def name_display(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    name_display.short_description = "Name"


# ==========================================
# COURSES
# ==========================================

@admin.register(Course)
class CourseAdmin(ImportMixin, ExportMixin, ModelAdmin):
    resource_class = CourseResource
    list_display = ("name", "code", "level", "teacher", "max_students", "is_active")
    list_filter = ("level", "is_active")
    search_fields = ("name", "code", "description")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
    
    fieldsets = (
        ("Course Information", {
            "fields": ("name", "slug", "code", "description", "level")
        }),
        ("Enrollment & Schedule", {
            "fields": ("teacher", "max_students", "start_date", "end_date")
        }),
        ("Documents", {
            "fields": ("curriculum_file",)
        }),
        ("SEO", {
            "fields": ("meta_description",),
            "classes": ("collapse",)
        }),
        ("Status", {
            "fields": ("is_active",)
        }),
    )


# ==========================================
# GALLERY MANAGEMENT
# ==========================================

class GalleryImageInline(TabularInline):
    model = GalleryImage
    extra = 3
    fields = ("image", "image_preview", "caption", "order")
    readonly_fields = ("image_preview",)

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<div class="field-image-preview">'
                '<img src="{}" style="max-height: 100px; max-width: 150px;"/>'
                '</div>',
                obj.image.url
            )
        return ""
    image_preview.short_description = "Preview"


@admin.register(GalleryAlbum)
class GalleryAlbumAdmin(ModelAdmin):
    list_display = ("title", "event_date", "image_count", "is_active")
    list_filter = ("is_active", "created_at")
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [GalleryImageInline]
    
    fieldsets = (
        ("Album Information", {
            "fields": ("title", "slug", "description", "thumbnail", "thumbnail_preview")
        }),
        ("Details", {
            "fields": ("event_date", "is_active")
        }),
    )
    readonly_fields = ("thumbnail_preview",)

    def thumbnail_preview(self, obj):
        if obj.thumbnail:
            return format_html(
                '<div class="field-image-preview">'
                '<img src="{}" />'
                '</div>',
                obj.thumbnail.url
            )
        return ""
    thumbnail_preview.short_description = "Thumbnail Preview"
    
    def image_count(self, obj):
        count = obj.images.count()
        return format_html(
            '<span style="background-color: #6c757d; color: white; padding: 3px 8px; border-radius: 3px;">{} images</span>',
            count
        )
    image_count.short_description = "Images"


@admin.register(GalleryImage)
class GalleryImageAdmin(ModelAdmin):
    list_display = ("caption", "album", "order")
    list_filter = ("album",)
    search_fields = ("caption",)
    ordering = ("album", "order")


# ==========================================
# EVENTS
# ==========================================

@admin.register(Event)
class EventAdmin(ModelAdmin):
    list_display = ("title", "event_type", "start_date", "is_active")
    list_filter = ("event_type", "is_active", "start_date")
    search_fields = ("title", "description", "location")
    prepopulated_fields = {"slug": ("title",)}
    show_view_on_site = False # Hide the calendar link
    
    fieldsets = (
        ("Event Information", {
            "fields": ("title", "slug", "description", "image", "image_preview")
        }),
        ("Event Details", {
            "fields": ("event_type", "location", "start_date", "end_date", "capacity")
        }),
        ("Status", {
            "fields": ("is_active", "is_featured")
        }),
    )
    readonly_fields = ("created_at", "updated_at", "image_preview")
    
    def image_preview(self, obj):
        if obj.image:
             return format_html(
                '<div class="field-image-preview">'
                '<img src="{}" style="max-height: 150px;" />'
                '</div>',
                obj.image.url
            )
        return ""
    image_preview.short_description = "Image Preview"

# ==========================================
# ADMISSIONS & CONTACT
# ==========================================

@admin.register(AdmissionForm)
class AdmissionFormAdmin(ModelAdmin):
    list_display = ("student_name", "applying_for_grade", "email", "phone", "status_badge", "submitted_at", "view_detail_btn")
    list_filter = ("status", "submitted_at", "applying_for_grade")
    search_fields = ("first_name", "last_name", "email", "parent_email")
    readonly_fields = ("submitted_at",)
    actions = ["export_to_excel", "export_to_csv"]
    change_list_template = "admin/cms/admissionform/change_list.html"
    
    fieldsets = (
        ("Student Information", {
            "fields": ("first_name", "last_name", "date_of_birth", "email", "phone")
        }),
        ("Current Education", {
            "fields": ("current_school", "current_grade", "applying_for_grade")
        }),
        ("Parent/Guardian Information", {
            "fields": ("parent_name", "parent_phone", "parent_email", "parent_occupation")
        }),
        ("Additional Information", {
            "fields": ("message", "submitted_at")
        }),
        ("Admin", {
            "fields": ("status", "notes", "reviewed_at")
        }),
    )
    
    def student_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    student_name.short_description = "Student Name"
    
    def status_badge(self, obj):
        colors = {
            "pending": "#ffc107",
            "under_review": "#17a2b8",
            "approved": "#28a745",
            "rejected": "#dc3545"
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.status, "#6c757d"), obj.get_status_display()
        )
    status_badge.short_description = "Status"
    
    def view_detail_btn(self, obj):
        return format_html(
            '<a class="button" href="{}/change/" style="background:#0052cc;color:white;padding:5px 10px;border-radius:4px;text-decoration:none;">View</a>',
            obj.pk
        )
    view_detail_btn.short_description = "Action"
    
    def has_add_permission(self, request):
        return False
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('export-excel/', self.admin_site.admin_view(self.export_excel_view), name='cms_admissionform_export_excel'),
            path('export-csv/', self.admin_site.admin_view(self.export_csv_view), name='cms_admissionform_export_csv'),
            path('view-table/', self.admin_site.admin_view(self.view_table), name='cms_admissionform_view_table'),
        ]
        return custom_urls + urls
    
    def view_table(self, request):
        """View all admission forms as Excel-like table"""
        queryset = AdmissionForm.objects.all().order_by('-submitted_at')
        context = {
            'title': 'Admission Forms - Table View',
            'admissions': queryset,
            'opts': self.model._meta,
        }
        return render(request, 'admin/cms/admissionform/view_table.html', context)
    
    def export_excel_view(self, request):
        """Export all admission forms to Excel"""
        if not OPENPYXL_AVAILABLE:
            return self.export_csv_view(request)
        
        wb = openpyxl.Workbook()
        ws = wb.active
        if ws is None:
            ws = wb.create_sheet()
        ws.title = "Admission Forms"
        
        # Header style
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="0052CC", end_color="0052CC", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        headers = [
            "ID", "First Name", "Last Name", "Date of Birth", "Email", "Phone",
            "Current School", "Current Grade", "Applying For Grade",
            "Parent Name", "Parent Phone", "Parent Email", "Parent Occupation",
            "Message", "Status", "Submitted At"
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border
        
        # Data rows
        queryset = AdmissionForm.objects.all().order_by('-submitted_at')
        for row, obj in enumerate(queryset, 2):
            data = [
                getattr(obj, "id", None), obj.first_name, obj.last_name,
                obj.date_of_birth.strftime("%Y-%m-%d") if obj.date_of_birth else "",
                obj.email, obj.phone, obj.current_school, obj.current_grade,
                obj.applying_for_grade, obj.parent_name, obj.parent_phone,
                obj.parent_email, obj.parent_occupation, obj.message,
                obj.get_status_display(),
                obj.submitted_at.strftime("%Y-%m-%d %H:%M") if obj.submitted_at else ""
            ]
            for col, value in enumerate(data, 1):
                cell = ws.cell(row=row, column=col, value=value)
                cell.border = thin_border
        
        # Auto-adjust column widths
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter # pyright: ignore[reportAttributeAccessIssue]
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            ws.column_dimensions[column].width = min(max_length + 2, 50)
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="admission_forms_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
        wb.save(response)
        return response
    
    def export_csv_view(self, request):
        """Export all admission forms to CSV"""
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="admission_forms_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            "ID", "First Name", "Last Name", "Date of Birth", "Email", "Phone",
            "Current School", "Current Grade", "Applying For Grade",
            "Parent Name", "Parent Phone", "Parent Email", "Parent Occupation",
            "Message", "Status", "Submitted At"
        ])
        
        queryset = AdmissionForm.objects.all().order_by('-submitted_at')
        for obj in queryset:
            writer.writerow([
                getattr(obj, "id", None), obj.first_name, obj.last_name,
                obj.date_of_birth.strftime("%Y-%m-%d") if obj.date_of_birth else "",
                obj.email, obj.phone, obj.current_school, obj.current_grade,
                obj.applying_for_grade, obj.parent_name, obj.parent_phone,
                obj.parent_email, obj.parent_occupation, obj.message,
                obj.get_status_display(),
                obj.submitted_at.strftime("%Y-%m-%d %H:%M") if obj.submitted_at else ""
            ])
        
        return response
    
    def export_to_excel(self, request, queryset):
        """Action to export selected to Excel"""
        if not OPENPYXL_AVAILABLE:
            return self.export_to_csv(request, queryset)
        wb = openpyxl.Workbook()
        ws = wb.active
        if ws is None:
            ws = wb.create_sheet()
        ws.title = "Selected Admissions"
        
        headers = ["ID", "Name", "Email", "Phone", "Applying For", "Status", "Submitted"]
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)
        
        for row, obj in enumerate(queryset, 2):
            ws.cell(row=row, column=1, value=getattr(obj, "id", None))
            ws.cell(row=row, column=2, value=f"{obj.first_name} {obj.last_name}")
            ws.cell(row=row, column=3, value=obj.email)
            ws.cell(row=row, column=4, value=obj.phone)
            ws.cell(row=row, column=5, value=obj.applying_for_grade)
            ws.cell(row=row, column=6, value=obj.get_status_display())
            ws.cell(row=row, column=7, value=obj.submitted_at.strftime("%Y-%m-%d") if obj.submitted_at else "")
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="selected_admissions_{datetime.now().strftime("%Y%m%d")}.xlsx"'
        wb.save(response)
        return response
    export_to_excel.short_description = "Export selected to Excel"
    
    def export_to_csv(self, request, queryset):
        """Action to export selected to CSV"""
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="selected_admissions_{datetime.now().strftime("%Y%m%d")}.csv"'
        
        writer = csv.writer(response)
        writer.writerow(["ID", "Name", "Email", "Phone", "Applying For", "Status", "Submitted"])
        
        for obj in queryset:
            writer.writerow([
                getattr(obj, "id", None), f"{obj.first_name} {obj.last_name}", obj.email, obj.phone,
                obj.applying_for_grade, obj.get_status_display(),
                obj.submitted_at.strftime("%Y-%m-%d") if obj.submitted_at else ""
            ])
        
        return response
    export_to_csv.short_description = "Export selected to CSV"


@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ("name", "email", "subject", "submitted_at")
    list_filter = ("submitted_at",)
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("submitted_at",)
    
    fieldsets = (
        ("Sender Information", {
            "fields": ("name", "email", "phone")
        }),
        ("Message", {
            "fields": ("subject", "message", "submitted_at")
        }),
    )

    def has_add_permission(self, request):
        return False

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('export-excel/', self.admin_site.admin_view(self.export_excel_view), name='cms_contactmessage_export_excel'),
            path('export-csv/', self.admin_site.admin_view(self.export_csv_view), name='cms_contactmessage_export_csv'),
            path('view-table/', self.admin_site.admin_view(self.view_table), name='cms_contactmessage_view_table'),
        ]
        return custom_urls + urls

    def view_table(self, request):
        queryset = ContactMessage.objects.all().order_by('-submitted_at')
        context = {
            'title': 'Contact Messages - Table View',
            'messages': queryset,
            'opts': self.model._meta,
        }
        return render(request, 'admin/cms/contactmessage/view_table.html', context)

    def export_excel_view(self, request):
        if not OPENPYXL_AVAILABLE:
            return self.export_csv_view(request)
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Contact Messages"
        
        headers = ["ID", "Name", "Email", "Phone", "Subject", "Message", "Submitted At"]
        ws.append(headers)
        
        for msg in ContactMessage.objects.all().order_by('-submitted_at'):
            ws.append([msg.id, msg.name, msg.email, msg.phone, msg.subject, msg.message, msg.submitted_at.replace(tzinfo=None)])
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=contact_messages.xlsx'
        wb.save(response)
        return response

    def export_csv_view(self, request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename=contact_messages.csv'
        writer = csv.writer(response)
        writer.writerow(["ID", "Name", "Email", "Phone", "Subject", "Message", "Submitted At"])
        for msg in ContactMessage.objects.all().order_by('-submitted_at'):
            writer.writerow([msg.id, msg.name, msg.email, msg.phone, msg.subject, msg.message, msg.submitted_at])
        return response


# ==========================================
# TESTIMONIALS
# ==========================================

@admin.register(Testimonial)
class TestimonialAdmin(ModelAdmin):
    list_display = ("author_name", "author_role", "featured", "is_active")
    list_filter = ("featured", "is_active", "created_at")
    search_fields = ("author_name", "content")
    
    fieldsets = (
        ("Author Information", {
            "fields": ("author_name", "author_role", "author_image", "author_image_preview")
        }),
        ("Testimonial", {
            "fields": ("content", "rating")
        }),
        ("Status", {
            "fields": ("featured", "is_active")
        }),
    )
    readonly_fields = ("created_at", "updated_at", "author_image_preview")

    def author_image_preview(self, obj):
        if obj.author_image:
             return format_html(
                '<div class="field-image-preview">'
                '<img src="{}" style="max-height: 100px; border-radius: 50%;" />'
                '</div>',
                obj.author_image.url
            )
        return ""
    author_image_preview.short_description = "Image Preview"

# ==========================================
# FAQ
# ==========================================

@admin.register(FAQ)
class FAQAdmin(ModelAdmin):
    list_display = ("question_preview", "category", "order", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("question", "answer")
    
    fieldsets = (
        ("Question & Answer", {
            "fields": ("question", "answer")
        }),
        ("Organization", {
            "fields": ("category", "order", "is_active")
        }),
    )
    
    def question_preview(self, obj):
        return obj.question if len(obj.question) <= 50 else obj.question[:47] + "..."
    question_preview.short_description = "Question"


# ==========================================
# ADMIN SITE CUSTOMIZATION
# ==========================================

admin.site.site_header = "AVN - Adarsh Vidya Niketan"
admin.site.site_title = "AVN Admin"
admin.site.index_title = "Welcome to AVN Management System"
admin.site.register(Newsletter, ModelAdmin)

@admin.register(SEOMetaTags)
class SEOMetaTagsAdmin(ModelAdmin):
    list_display = ('page_name', 'title', 'description', 'og_image_preview')
    search_fields = ('page_name', 'title')
    
    fields = ('page_name', 'title', 'description', 'keywords', 'og_image', 'og_image_preview')
    readonly_fields = ('og_image_preview',)

    def og_image_preview(self, obj):
        if obj.og_image:
             return format_html(
                '<div class="field-image-preview">'
                '<img src="{}" style="max-height: 150px;" />'
                '</div>',
                obj.og_image.url
            )
        return ""
    og_image_preview.short_description = "OG Image Preview"


@admin.register(MediaAsset)
class MediaAssetAdmin(ModelAdmin):
    list_display = ('title', 'usage', 'image_preview_small', 'created_at')
    list_filter = ('usage',)
    search_fields = ('title', 'description')
    
    fields = ('title', 'description', 'image', 'image_preview', 'alt_text', 'usage')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
             return format_html(
                '<div class="field-image-preview">'
                '<img src="{}" style="max-height: 200px;" />'
                '</div>',
                obj.image.url
            )
        return ""
    image_preview.short_description = "Preview"

    def image_preview_small(self, obj):
        if obj.image:
             return format_html(
                '<img src="{}" style="max-height: 50px; border-radius: 4px;" />',
                obj.image.url
            )
        return ""
    image_preview_small.short_description = "Image"


# ==========================================
# ACADEMICS - EXAM ROUTINES
# ==========================================

@admin.register(ExamRoutine)
class ExamRoutineAdmin(ModelAdmin):
    list_display = ('title', 'level', 'file_type', 'is_published', 'published_date')
    list_filter = ('level', 'is_published', 'published_date')
    search_fields = ('title', 'description')
    list_editable = ('is_published',)
    
    def file_type(self, obj):
        if obj.file:
            ext = obj.file.name.split('.')[-1].upper()
            return format_html('<span class="badge bg-info">{}</span>', ext)
        return "-"
    file_type.short_description = "Type"


# ==========================================
# ACADEMICS - EXAM RESULTS
# ==========================================

class StudentResultInline(TabularInline):
    model = StudentResult
    extra = 0
    fields = ('roll_number', 'name', 'dob', 'gpa', 'grade')
    readonly_fields = ('roll_number', 'name', 'dob', 'gpa', 'grade')
    can_delete = False
    max_num = 0
    
    def has_add_permission(self, request, obj=None):
        return False


@admin.register(ResultBatch)
class ResultBatchAdmin(ModelAdmin):
    list_display = ('title', 'level', 'academic_year', 'result_count', 'is_published', 'created_at')
    list_filter = ('level', 'is_published', 'academic_year')
    search_fields = ('title', 'description')
    list_editable = ('is_published',)
    prepopulated_fields = {'slug': ('title', 'academic_year')}
    inlines = [StudentResultInline]
    
    fieldsets = (
        ('Batch Information', {
            'fields': ('title', 'level', 'academic_year', 'slug', 'description')
        }),
        ('Upload Results', {
            'fields': ('csv_file',),
            'description': 'Upload a CSV file to bulk import student results.'
        }),
        ('Publishing', {
            'fields': ('is_published',),
            'description': 'Check this box to make results visible to students.'
        }),
    )
    
    def result_count(self, obj):
        count = obj.results.count()
        return format_html('<span class="badge bg-primary">{} students</span>', count)
    result_count.short_description = "Results"
    
    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('import-preview/', self.admin_site.admin_view(self.import_preview_view), name='cms_resultbatch_import_preview'),
            path('confirm-import/', self.admin_site.admin_view(self.confirm_import_view), name='cms_resultbatch_confirm_import'),
        ]
        return custom_urls + urls

    def response_post_save_add(self, request, obj):
        if request.session.pop('_redirect_to_preview', False):
            from django.shortcuts import redirect
            return redirect('admin:cms_resultbatch_import_preview')
        return super().response_post_save_add(request, obj)

    def response_post_save_change(self, request, obj):
        if request.session.pop('_redirect_to_preview', False):
            from django.shortcuts import redirect
            return redirect('admin:cms_resultbatch_import_preview')
        return super().response_post_save_change(request, obj)

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        
        if obj.csv_file:
            try:
                from .excel_parser import parse_student_ledger
                from django.contrib import messages
                import json
                
                raw_data = obj.csv_file.read()
                filename = obj.csv_file.name
                
                parsed_res = parse_student_ledger(raw_data, filename)
                
                if parsed_res.get('error'):
                    messages.error(request, f"File Import Error: {parsed_res['error']}")
                    return
                    
                students = parsed_res.get('students', [])
                if not students:
                    messages.warning(request, "No student records could be extracted from the uploaded file.")
                    return
                    
                # Auto-update batch metadata if parsed cleanly and blank
                metadata = parsed_res.get('metadata', {})
                if metadata.get('title') and (not obj.title or obj.title == 'Untitled'):
                    obj.title = metadata['title']
                if metadata.get('academic_year') and not obj.academic_year:
                    obj.academic_year = metadata['academic_year']
                if metadata.get('level'):
                    obj.level = metadata['level']
                obj.save()
                
                # Save staging info into session for Admin Preview & Verification
                request.session['staged_import_batch_id'] = obj.pk
                request.session['staged_import_data'] = parsed_res
                request.session['_redirect_to_preview'] = True
                
                messages.info(request, f"Extracted {len(students)} student records. Please verify and confirm below before publishing.")
                
            except Exception as e:
                import traceback
                print(traceback.format_exc())
                from django.contrib import messages
                messages.error(request, f"Import Error: {str(e)}")

    def import_preview_view(self, request):
        from django.shortcuts import render, redirect
        from django.contrib import messages
        import json

        batch_id = request.session.get('staged_import_batch_id')
        staged_data = request.session.get('staged_import_data')

        if not batch_id or not staged_data:
            messages.warning(request, "No pending result import found.")
            return redirect('admin:cms_resultbatch_changelist')

        try:
            batch = ResultBatch.objects.get(pk=batch_id)
        except ResultBatch.DoesNotExist:
            messages.error(request, "Target Result Batch no longer exists.")
            return redirect('admin:cms_resultbatch_changelist')

        context = {
            **self.admin_site.each_context(request),
            'opts': self.model._meta,
            'title': f"Verify Import: {batch.title}",
            'batch': batch,
            'metadata': staged_data.get('metadata', {}),
            'students': staged_data.get('students', []),
            'subjects': staged_data.get('subjects_found', []),
            'parsed_data_json_str': json.dumps(staged_data),
        }
        return render(request, "admin/cms/resultbatch/import_preview.html", context)

    def confirm_import_view(self, request):
        from django.shortcuts import redirect
        from django.contrib import messages
        from datetime import datetime
        import json

        if request.method != "POST":
            return redirect('admin:cms_resultbatch_changelist')

        batch_id = request.session.get('staged_import_batch_id')
        raw_json = request.POST.get('parsed_data_json', '')

        if not batch_id or not raw_json:
            messages.error(request, "Invalid import confirmation session.")
            return redirect('admin:cms_resultbatch_changelist')

        try:
            batch = ResultBatch.objects.get(pk=batch_id)
        except ResultBatch.DoesNotExist:
            messages.error(request, "Result Batch not found.")
            return redirect('admin:cms_resultbatch_changelist')

        staged_data = json.loads(raw_json)
        students = staged_data.get('students', [])

        # Update Batch Info from Form
        batch.title = request.POST.get('batch_title', batch.title).strip()
        batch.academic_year = request.POST.get('academic_year', batch.academic_year).strip()
        batch.level = request.POST.get('level', batch.level)
        batch.is_published = (request.POST.get('is_published') == '1')
        batch.save()

        created_count = 0
        updated_count = 0

        # Process each student row with inline edits
        for idx, orig_student in enumerate(students):
            roll = request.POST.get(f'student_{idx}_roll', orig_student.get('roll_number', '')).strip()
            name = request.POST.get(f'student_{idx}_name', orig_student.get('name', '')).strip()
            dob_str = request.POST.get(f'student_{idx}_dob', '').strip()
            gpa_str = request.POST.get(f'student_{idx}_gpa', orig_student.get('gpa', '')).strip()
            total_str = request.POST.get(f'student_{idx}_total', orig_student.get('total_marks', '')).strip()
            rank_str = request.POST.get(f'student_{idx}_rank', orig_student.get('rank', '')).strip()
            grade = request.POST.get(f'student_{idx}_grade', orig_student.get('grade', '')).strip()

            if not roll or not name:
                continue

            dob = None
            if dob_str:
                for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%Y/%m/%d'):
                    try:
                        dob = datetime.strptime(dob_str, fmt).date()
                        break
                    except ValueError:
                        pass

            def parse_num(val):
                try: return float(val)
                except: return None

            def parse_int_num(val):
                try: return int(float(val))
                except: return None

            gpa_num = parse_num(gpa_str)
            total_num = parse_num(total_str)
            rank_num = parse_int_num(rank_str)

            result_data = {
                'subjects': orig_student.get('subjects', []),
                'gpa': gpa_str,
                'rank': rank_num,
                'total_marks': total_str,
                'percentage': orig_student.get('percentage'),
                'raw_columns': orig_student.get('raw_columns', {}),
                'metadata': {
                    'class': staged_data.get('metadata', {}).get('class_name', ''),
                    'division': orig_student.get('division', '')
                }
            }

            obj_result, created = StudentResult.objects.update_or_create(
                batch=batch,
                roll_number=roll,
                defaults={
                    'name': name,
                    'dob': dob,
                    'result_data': result_data,
                    'total_marks': total_num,
                    'gpa': gpa_num,
                    'percentage': parse_num(orig_student.get('percentage')),
                    'grade': grade,
                    'division': orig_student.get('division', ''),
                }
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

        # Clear session
        request.session.pop('staged_import_batch_id', None)
        request.session.pop('staged_import_data', None)

        messages.success(request, f"Successfully published Batch '{batch.title}'! ({created_count} created, {updated_count} updated)")
        return redirect('admin:cms_resultbatch_changelist')


@admin.register(StudentResult)
class StudentResultAdmin(ModelAdmin):
    list_display = ('roll_number', 'name', 'batch', 'gpa', 'grade')
    list_filter = ('batch', 'grade')
    search_fields = ('roll_number', 'name', 'batch__title', 'batch__academic_year')
    readonly_fields = ('batch', 'roll_number', 'name', 'dob', 'result_data', 'total_marks', 'gpa', 'percentage', 'grade', 'division')
    
    def has_add_permission(self, request):
        return False


# ==========================================
# PUSH NOTIFICATIONS
# ==========================================

@admin.register(PushSubscription)
class PushSubscriptionAdmin(ModelAdmin):
    list_display = ('endpoint_short', 'user_agent_short', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('endpoint', 'user_agent')
    readonly_fields = ('endpoint', 'p256dh', 'auth', 'user_agent', 'created_at')
    actions = ['deactivate_subscriptions', 'activate_subscriptions']
    
    fieldsets = (
        ('Subscription Details', {
            'fields': ('endpoint', 'p256dh', 'auth')
        }),
        ('Device Info', {
            'fields': ('user_agent', 'created_at')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )
    
    def endpoint_short(self, obj):
        return obj.endpoint[:60] + '...' if len(obj.endpoint) > 60 else obj.endpoint
    endpoint_short.short_description = 'Endpoint'
    
    def user_agent_short(self, obj):
        if not obj.user_agent:
            return '-'
        return obj.user_agent[:50] + '...' if len(obj.user_agent) > 50 else obj.user_agent
    user_agent_short.short_description = 'Device'
    
    def deactivate_subscriptions(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} subscriptions deactivated.')
    deactivate_subscriptions.short_description = 'Deactivate selected subscriptions'
    
    def activate_subscriptions(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} subscriptions activated.')
    activate_subscriptions.short_description = 'Activate selected subscriptions'
    
    def has_add_permission(self, request):
        return False


@admin.register(NotificationLog)
class NotificationLogAdmin(ReadOnlyAdmin):
    list_display = ('title', 'notification_type', 'success_count', 'failure_count', 'sent_at')
    list_filter = ('notification_type', 'sent_at')
    search_fields = ('title', 'body')
    
    fieldsets = (
        ('Notification', {
            'fields': ('notification_type', 'title', 'body', 'url')
        }),
        ('Statistics', {
            'fields': ('content_id', 'success_count', 'failure_count', 'sent_at')
        }),
    )

@admin.register(Career)
class CareerAdmin(ModelAdmin):
    list_display = ('title', 'job_type', 'location', 'deadline', 'application_count', 'is_published', 'created_at')
    list_filter = ('job_type', 'is_published', 'deadline')
    search_fields = ('title', 'description', 'requirements')
    prepopulated_fields = {'slug': ('title',)}

    def application_count(self, obj):
        count = obj.applications.count()
        url = reverse('admin:cms_jobapplication_changelist') + f'?job__id__exact={obj.id}'
        return format_html('<a href="{}" style="font-weight:bold;color:var(--primary-600);">{} Apps</a>', url, count)
    application_count.short_description = 'Applications'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'job_type', 'location', 'salary_range', 'deadline', 'is_published')
        }),
        ('Job Description', {
            'fields': ('description', 'requirements')
        }),
    )

@admin.register(JobApplication)
class JobApplicationAdmin(ModelAdmin):
    list_display = ('full_name', 'job_link', 'email', 'phone', 'resume_link', 'status', 'created_at')
    list_filter = ('status', 'job', 'created_at')
    search_fields = ('full_name', 'email', 'phone', 'cover_letter')
    readonly_fields = ('created_at', 'updated_at', 'resume_preview')
    list_editable = ('status',)
    
    fieldsets = (
        ('Applicant Information', {
            'fields': ('job', 'full_name', 'email', 'phone', 'resume', 'resume_preview', 'cover_letter')
        }),
        ('Application Status', {
            'fields': ('status', 'created_at', 'updated_at')
        }),
    )

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('export-excel/', self.admin_site.admin_view(self.export_excel_view), name='cms_jobapplication_export_excel'),
            path('export-csv/', self.admin_site.admin_view(self.export_csv_view), name='cms_jobapplication_export_csv'),
            path('view-table/', self.admin_site.admin_view(self.view_table), name='cms_jobapplication_view_table'),
        ]
        return custom_urls + urls

    def view_table(self, request):
        queryset = JobApplication.objects.all().order_by('-created_at')
        context = {
            'title': 'Job Applications - Table View',
            'applications': queryset,
            'opts': self.model._meta,
        }
        return render(request, 'admin/cms/jobapplication/view_table.html', context)

    def export_excel_view(self, request):
        if not OPENPYXL_AVAILABLE:
            return self.export_csv_view(request)
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Job Applications"
        
        headers = ["ID", "Job", "Full Name", "Email", "Phone", "Status", "Resume URL", "Submitted At"]
        ws.append(headers)
        
        for app in JobApplication.objects.all():
            ws.append([app.id, str(app.job), app.full_name, app.email, app.phone, app.status, app.resume.url if app.resume else "", app.created_at.replace(tzinfo=None)])
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=job_applications.xlsx'
        wb.save(response)
        return response

    def export_csv_view(self, request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename=job_applications.csv'
        writer = csv.writer(response)
        writer.writerow(["ID", "Job", "Full Name", "Email", "Phone", "Status", "Resume URL", "Submitted At"])
        for app in JobApplication.objects.all():
            writer.writerow([app.id, str(app.job), app.full_name, app.email, app.phone, app.status, app.resume.url if app.resume else "", app.created_at])
        return response

    def job_link(self, obj):
        url = reverse("admin:cms_career_change", args=[obj.job.id])
        return format_html('<a href="{}" style="font-weight:bold;color:var(--primary-600);">{}</a>', url, obj.job.title)
    job_link.short_description = 'Position'

    def resume_link(self, obj):
        if obj.resume:
            return format_html('<a href="{}" target="_blank" class="btn btn-sm btn-outline-primary"><i class="material-symbols-outlined" style="font-size:16px;vertical-align:middle;">download</i> View CV</a>', obj.resume.url)
        return "No Resume"
    resume_link.short_description = 'CV'

    def resume_preview(self, obj):
        if obj.resume:
            if obj.resume.name.lower().endswith('.pdf'):
                return format_html(
                    '<iframe src="{}" width="100%" height="800px" style="border:2px solid #ddd; border-radius:12px; background:#f4f4f4;"></iframe>',
                    obj.resume.url
                )
            return format_html('<a href="{}" target="_blank">Download Resume ({})</a>', obj.resume.url, obj.full_name)
        return "No Resume uploaded"
    resume_preview.short_description = 'CV Preview'


@admin.register(AcademicLevelCard)
class AcademicLevelCardAdmin(ModelAdmin):
    list_display = ["badge_text", "title", "order", "is_active", "created_at"]
    list_editable = ["order", "is_active"]
    search_fields = ["title", "badge_text", "description"]