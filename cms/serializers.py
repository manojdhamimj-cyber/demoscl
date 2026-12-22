from rest_framework import serializers

from .models import (FAQ, AdmissionForm, BlogCategory, ContactMessage, Course,
                     Event, Post, Staff, Testimonial)


class BlogCategorySerializer(serializers.ModelSerializer):
    post_count = serializers.SerializerMethodField()
    
    class Meta:
        model = BlogCategory
        fields = ['id', 'name', 'slug', 'description', 'icon', 'post_count']
    
    def get_post_count(self, obj):
        return obj.post_set.filter(is_published=True).count()


class PostSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    tags = serializers.StringRelatedField(many=True, read_only=True)
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'author', 'excerpt', 'featured_image',
            'category', 'category_name', 'tags', 'content',
            'views', 'featured', 'is_published', 'published_date',
            'meta_title', 'meta_description', 'created_at', 'updated_at'
        ]
        read_only_fields = ['views', 'created_at', 'updated_at']


class PostListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'author', 'excerpt', 'featured_image',
            'category', 'category_name', 'views', 'featured',
            'published_date'
        ]


class CourseSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)
    level_display = serializers.CharField(source='get_level_display', read_only=True)
    
    class Meta:
        model = Course
        fields = [
            'id', 'name', 'slug', 'code', 'description', 'level',
            'level_display', 'teacher', 'teacher_name', 'max_students',
            'start_date', 'end_date', 'meta_description',
            'is_active', 'created_at'
        ]
        read_only_fields = ['created_at']


class EventSerializer(serializers.ModelSerializer):
    event_type_display = serializers.CharField(source='get_event_type_display', read_only=True)
    
    class Meta:
        model = Event
        fields = [
            'id', 'title', 'slug', 'description', 'start_date', 'end_date',
            'location', 'image', 'event_type', 'event_type_display',
            'is_featured', 'capacity', 'is_active', 'created_at'
        ]
        read_only_fields = ['created_at']


class StaffSerializer(serializers.ModelSerializer):
    designation_display = serializers.CharField(source='get_designation_display', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Staff
        fields = [
            'id', 'full_name', 'first_name', 'last_name', 'designation',
            'designation_display', 'category', 'category_display', 'order', 'department', 'bio', 'photo', 'email',
            'phone', 'qualification', 'experience_years', 'social_facebook',
            'social_twitter', 'social_linkedin', 'is_active'
        ]
    
    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"


class FAQSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = FAQ
        fields = [
            'id', 'question', 'answer', 'category', 'category_display',
            'order', 'is_active'
        ]


class TestimonialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Testimonial
        fields = [
            'id', 'author_name', 'author_role', 'author_image', 'content',
            'rating', 'featured', 'created_at'
        ]
        read_only_fields = ['created_at']


class AdmissionFormSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = AdmissionForm
        fields = [
            'id', 'first_name', 'last_name', 'date_of_birth', 'email', 'phone',
            'current_school', 'current_grade', 'applying_for_grade',
            'parent_name', 'parent_phone', 'parent_email', 'parent_occupation',
            'message', 'status', 'status_display', 'submitted_at'
        ]
        read_only_fields = ['status', 'submitted_at']


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = [
            'id', 'name', 'email', 'phone', 'subject', 'message',
            'is_read', 'replied', 'submitted_at'
        ]
        read_only_fields = ['is_read', 'replied', 'submitted_at']