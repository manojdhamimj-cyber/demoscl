from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import (FAQ, AdmissionForm, BlogCategory, ContactMessage, Course,
                     Event, Post, Staff, Testimonial)
from .serializers import (AdmissionFormSerializer, BlogCategorySerializer,
                          ContactMessageSerializer, CourseSerializer,
                          EventSerializer, FAQSerializer, PostListSerializer,
                          PostSerializer, StaffSerializer,
                          TestimonialSerializer)


class PostViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for blog posts.
    
    Features:
    - List all published posts
    - Filter by category, featured status
    - Search by title, author, content
    - Get single post details
    """
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'featured', 'is_published']
    search_fields = ['title', 'author', 'content', 'excerpt']
    ordering_fields = ['published_date', 'views', 'created_at']
    ordering = ['-published_date']
    
    def get_queryset(self):
        return Post.objects.filter(is_published=True).select_related('category').prefetch_related('tags')
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PostListSerializer
        return PostSerializer
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured posts"""
        posts = self.get_queryset().filter(featured=True)[:5]
        serializer = PostListSerializer(posts, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def increment_views(self, request, pk=None):
        """Increment view count"""
        post = self.get_object()
        post.views += 1
        post.save(update_fields=['views'])
        return Response({'views': post.views})


class CourseViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for courses.
    
    Features:
    - List all active courses
    - Filter by level
    - Search by course name, code, description
    """
    permission_classes = [AllowAny]
    queryset = Course.objects.filter(is_active=True).select_related('teacher')
    serializer_class = CourseSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['level']
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['name', 'level']
    ordering = ['level', 'name']


class EventViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for events.
    
    Features:
    - List all active events
    - Filter by event type
    - Get featured events
    - Upcoming events
    """
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['event_type', 'is_featured']
    search_fields = ['title', 'description', 'location']
    ordering = ['start_date']
    
    def get_queryset(self):
        return Event.objects.filter(is_active=True)
    
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming events"""
        from django.utils import timezone
        events = self.get_queryset().filter(start_date__gte=timezone.now())[:10]
        serializer = self.get_serializer(events, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured events"""
        events = self.get_queryset().filter(is_featured=True)[:5]
        serializer = self.get_serializer(events, many=True)
        return Response(serializer.data)


class StaffViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for staff members.
    
    Features:
    - List all active staff
    - Filter by designation, department
    - Search by name, email
    """
    permission_classes = [AllowAny]
    queryset = Staff.objects.filter(is_active=True)
    serializer_class = StaffSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['designation', 'category', 'department']
    search_fields = ['first_name', 'last_name', 'email', 'department']
    ordering = ['order', 'first_name']


class FAQViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for FAQs.
    
    Features:
    - List all FAQs
    - Filter by category
    """
    permission_classes = [AllowAny]
    queryset = FAQ.objects.filter(is_active=True)
    serializer_class = FAQSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['category']
    ordering = ['category', 'order']


class TestimonialViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for testimonials.
    
    Features:
    - List all testimonials
    - Filter featured testimonials
    """
    permission_classes = [AllowAny]
    queryset = Testimonial.objects.filter(is_active=True)
    serializer_class = TestimonialSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['featured']
    ordering = ['-featured', '-created_at']


class AdmissionFormViewSet(viewsets.ModelViewSet):
    """
    API endpoint for admission forms.
    
    Features:
    - Create new admission form (public)
    - View submissions (admin only)
    """
    serializer_class = AdmissionFormSerializer
    
    def get_permissions(self):
        if self.action == 'create':
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticatedOrReadOnly]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return AdmissionForm.objects.all()
        return AdmissionForm.objects.none()
    
    @action(detail=False, methods=['post'])
    def submit(self, request):
        """Submit admission form"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'detail': 'Admission form submitted successfully'},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ContactMessageViewSet(viewsets.ModelViewSet):
    """
    API endpoint for contact messages.
    
    Features:
    - Submit contact form (public)
    - View messages (admin only)
    """
    serializer_class = ContactMessageSerializer
    
    def get_permissions(self):
        if self.action == 'create':
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticatedOrReadOnly]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return ContactMessage.objects.all()
        return ContactMessage.objects.none()
    
    @action(detail=False, methods=['post'])
    def submit(self, request):
        """Submit contact form"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'detail': 'Message sent successfully'},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)