from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.urls import path
from django.utils.html import format_html
from django.db.models import Avg
from django.contrib.auth.models import User, Group
from .models import Course, Lesson, Enrollment, LessonProgress, Feedback

# Custom Admin Site Branding
admin.site.site_header = "CAPACITY CONNECT — Management Console"
admin.site.site_title = "Capacity Connect Admin"
admin.site.index_title = "Portal Administration & Executive Dashboard"

# Remove Groups tab completely from Django Admin (preserves DB records and auth)
if admin.site.is_registered(Group):
    admin.site.unregister(Group)

# Replace default User admin with strict read-only view (no add, edit, delete, or password access)
if admin.site.is_registered(User):
    admin.site.unregister(User)


@admin.register(User)
class RestrictedUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    fields = ('username', 'first_name', 'last_name', 'email', 'is_active', 'is_staff', 'date_joined', 'last_login')
    readonly_fields = ('username', 'first_name', 'last_name', 'email', 'is_active', 'is_staff', 'date_joined', 'last_login')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return bool(request.user and request.user.is_active and request.user.is_staff)

    def get_actions(self, request):
        return {}

    def get_urls(self):
        def deny_password_access(request, *args, **kwargs):
            raise PermissionDenied("Administrator access to user password management is disabled.")

        custom_urls = [
            path('<path:object_id>/password/', self.admin_site.admin_view(deny_password_access), name='auth_user_password_change'),
        ]
        return custom_urls + super().get_urls()


# ==============================================================================
# Executive Dashboard Context Injection
# ==============================================================================
original_admin_index = admin.site.index


def professional_admin_index(request, extra_context=None):
    total_students = User.objects.filter(is_staff=False).count()
    total_courses = Course.objects.count()
    total_lessons = Lesson.objects.count()
    total_enrollments = Enrollment.objects.count()
    completed_enrollments = Enrollment.objects.filter(completed=True).count()
    
    completion_rate = int((completed_enrollments / total_enrollments) * 100) if total_enrollments > 0 else 0
    total_feedbacks = Feedback.objects.count()
    avg_rating = Feedback.objects.aggregate(Avg('rating'))['rating__avg']

    recent_enrollments = Enrollment.objects.select_related('user', 'course').order_by('-enrolled_at')[:6]
    recent_feedbacks = Feedback.objects.select_related('user', 'course').order_by('-created_at')[:5]
    recent_courses = Course.objects.order_by('-created_at')[:4]

    dashboard_context = {
        'total_students': total_students,
        'total_courses': total_courses,
        'total_lessons': total_lessons,
        'total_enrollments': total_enrollments,
        'completed_enrollments': completed_enrollments,
        'completion_rate': completion_rate,
        'total_feedbacks': total_feedbacks,
        'avg_rating': round(avg_rating, 1) if avg_rating else 'N/A',
        'recent_enrollments': recent_enrollments,
        'recent_feedbacks': recent_feedbacks,
        'recent_courses': recent_courses,
    }

    if extra_context:
        dashboard_context.update(extra_context)

    return original_admin_index(request, extra_context=dashboard_context)


admin.site.index = professional_admin_index


# ==============================================================================
# Model Admin Configurations
# ==============================================================================

class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1
    fields = ('order', 'title', 'content')
    classes = ['collapse']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'category_badge',
        'instructor',
        'level_badge',
        'duration',
        'total_lessons_count',
        'total_enrolled_count',
        'created_at'
    )
    list_filter = ('category', 'level', 'created_at')
    search_fields = ('title', 'description', 'instructor')
    ordering = ('-created_at',)
    inlines = [LessonInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'category', 'instructor', 'level', 'duration')
        }),
        ('Curriculum & Content', {
            'fields': ('description',)
        }),
        ('Media Banner (Optional)', {
            'fields': ('image',),
            'classes': ('collapse',)
        }),
    )

    def category_badge(self, obj):
        colors = {
            'Digital Literacy': '#142D4E',
            'Web Development': '#0f766e',
            'Data Analysis': '#0369a1',
            'Programming': '#4338ca',
            'Professional Skills': '#854d0e',
        }
        bg = colors.get(obj.category, '#374151')
        return format_html(
            '<span style="background-color: {}; color: #fff; padding: 3px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">{}</span>',
            bg, obj.category
        )
    category_badge.short_description = 'Category'

    def level_badge(self, obj):
        colors = {
            'Beginner': '#166534',
            'Intermediate': '#854d0e',
            'Advanced': '#991b1b',
        }
        bg = colors.get(obj.level, '#374151')
        return format_html(
            '<span style="background-color: {}; color: #fff; padding: 2px 7px; border-radius: 4px; font-size: 11px; font-weight: 600;">{}</span>',
            bg, obj.level
        )
    level_badge.short_description = 'Level'

    def total_lessons_count(self, obj):
        count = obj.lessons.count()
        return format_html('<strong>{}</strong> lessons', count)
    total_lessons_count.short_description = 'Lessons'

    def total_enrolled_count(self, obj):
        count = obj.enrollments.count()
        return format_html('<strong>{}</strong> students', count)
    total_enrolled_count.short_description = 'Enrolled'


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('order', 'title', 'course', 'content_preview', 'created_at')
    list_display_links = ('title',)
    list_editable = ('order',)
    list_filter = ('course', 'created_at')
    search_fields = ('title', 'content', 'course__title')
    ordering = ('course', 'order')
    list_per_page = 25

    def content_preview(self, obj):
        if len(obj.content) > 60:
            return obj.content[:60] + "..."
        return obj.content
    content_preview.short_description = 'Content Summary'


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'enrolled_at', 'completed')
    list_editable = ('completed',)
    list_filter = ('completed', 'enrolled_at', 'course')
    search_fields = ('user__username', 'user__email', 'course__title')
    ordering = ('-enrolled_at',)


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'lesson', 'get_course', 'completed', 'completed_at')
    list_editable = ('completed',)
    list_filter = ('completed', 'lesson__course')
    search_fields = ('user__username', 'lesson__title', 'lesson__course__title')

    def get_course(self, obj):
        return obj.lesson.course.title
    get_course.short_description = 'Course'


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('course', 'user', 'rating_stars', 'short_comment', 'created_at')
    list_filter = ('rating', 'created_at', 'course')
    search_fields = ('user__username', 'course__title', 'comment')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

    def rating_stars(self, obj):
        stars = "★" * obj.rating + "☆" * (5 - obj.rating)
        return format_html(
            '<span style="color: #f59e0b; font-size: 14px; font-weight: bold;">{} ({}/5)</span>',
            stars, obj.rating
        )
    rating_stars.short_description = 'Rating'

    def short_comment(self, obj):
        if not obj.comment:
            return format_html('<em style="color: #9ca3af;">No comment</em>')
        return obj.comment[:60] + ('...' if len(obj.comment) > 60 else '')
    short_comment.short_description = 'Comment'
