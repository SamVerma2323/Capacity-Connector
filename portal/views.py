from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Avg

from .models import Course, Lesson, Enrollment, LessonProgress, Feedback
from .forms import RegisterForm, StyledLoginForm, FeedbackForm

# Public Views

def home(request):
    featured_courses = Course.objects.all()[:3]
    categories = Course.CATEGORY_CHOICES
    return render(request, 'portal/home.html', {
        'featured_courses': featured_courses,
        'categories': categories,
    })


def about(request):
    return render(request, 'portal/about.html')


def course_list(request):
    courses = Course.objects.all()

    # Search filter
    search_query = request.GET.get('q', '').strip()
    if search_query:
        courses = courses.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(instructor__icontains=search_query)
        )

    # Category filter
    category = request.GET.get('category', '').strip()
    if category:
        courses = courses.filter(category=category)

    # Level filter
    level = request.GET.get('level', '').strip()
    if level:
        courses = courses.filter(level=level)

    categories = Course.CATEGORY_CHOICES
    levels = Course.LEVEL_CHOICES

    return render(request, 'portal/course_list.html', {
        'courses': courses,
        'search_query': search_query,
        'selected_category': category,
        'selected_level': level,
        'categories': categories,
        'levels': levels,
    })


def _get_next_incomplete_course(user, current_course):
    """Return the next enrolled course for this user that is not yet completed."""
    other_enrollments = (
        Enrollment.objects.filter(user=user, completed=False)
        .exclude(course=current_course)
        .select_related('course')
        .order_by('enrolled_at')
    )
    for enr in other_enrollments:
        total = enr.course.lessons.count()
        done = LessonProgress.objects.filter(
            user=user,
            lesson__course=enr.course,
            completed=True,
        ).count()
        if total == 0 or done < total:
            return enr.course
    return None


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    lessons = course.lessons.all().order_by('order')
    feedbacks = course.feedbacks.all().select_related('user')
    avg_rating = feedbacks.aggregate(Avg('rating'))['rating__avg']

    is_enrolled = False
    is_course_completed = False
    next_incomplete_course = None
    user_progress_count = 0
    progress_percentage = 0

    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
        if enrollment:
            is_enrolled = True
            total_lessons = lessons.count()
            if total_lessons > 0:
                completed_count = LessonProgress.objects.filter(
                    user=request.user,
                    lesson__course=course,
                    completed=True
                ).count()
                user_progress_count = completed_count
                progress_percentage = int((completed_count / total_lessons) * 100)
                if completed_count == total_lessons:
                    is_course_completed = True
                    next_incomplete_course = _get_next_incomplete_course(request.user, course)

    return render(request, 'portal/course_detail.html', {
        'course': course,
        'lessons': lessons,
        'feedbacks': feedbacks,
        'avg_rating': round(avg_rating, 1) if avg_rating else None,
        'is_enrolled': is_enrolled,
        'is_course_completed': is_course_completed,
        'next_incomplete_course': next_incomplete_course,
        'user_progress_count': user_progress_count,
        'progress_percentage': progress_percentage,
    })


# ==========================================
# Authentication Views
# ==========================================

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to Capacity Connect, {user.first_name or user.username}! Your account has been created.")
            return redirect('dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RegisterForm()

    return render(request, 'portal/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin:index')
        return redirect('dashboard')

    next_url = request.GET.get('next', '')

    if request.method == 'POST':
        form = StyledLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            if request.POST.get('next'):
                return redirect(request.POST.get('next'))
            if user.is_staff or user.is_superuser:
                return redirect('admin:index')
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = StyledLoginForm(request)

    return render(request, 'portal/login.html', {
        'form': form,
        'next': next_url,
    })


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


# ==========================================
# Student Dashboard & Enrollment Views
# ==========================================

@login_required
def enroll_course(request, pk):
    if request.method != 'POST':
        return redirect('course_detail', pk=pk)

    course = get_object_or_404(Course, pk=pk)
    enrollment, created = Enrollment.objects.get_or_create(user=request.user, course=course)

    if created:
        messages.success(request, f"Successfully enrolled in {course.title}!")
    else:
        messages.info(request, f"You are already enrolled in {course.title}.")

    # If course has lessons, redirect to the first lesson directly
    first_lesson = course.lessons.order_by('order').first()
    if first_lesson:
        return redirect('lesson_detail', course_id=course.pk, lesson_id=first_lesson.pk)
    return redirect('course_detail', pk=course.pk)


@login_required
def dashboard_view(request):
    enrollments = Enrollment.objects.filter(user=request.user).select_related('course')

    enrolled_data = []
    total_completed_courses = 0

    for enr in enrollments:
        total_lessons = enr.course.lessons.count()
        completed_lessons = LessonProgress.objects.filter(
            user=request.user,
            lesson__course=enr.course,
            completed=True
        ).count()

        percentage = int((completed_lessons / total_lessons) * 100) if total_lessons > 0 else 0
        if percentage == 100 and not enr.completed:
            enr.completed = True
            enr.save(update_fields=['completed'])

        if enr.completed or percentage == 100:
            total_completed_courses += 1

        first_uncompleted_lesson = enr.course.lessons.exclude(
            progress_records__user=request.user,
            progress_records__completed=True
        ).order_by('order').first()

        next_lesson = first_uncompleted_lesson or enr.course.lessons.order_by('order').first()

        enrolled_data.append({
            'enrollment': enr,
            'course': enr.course,
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'percentage': percentage,
            'next_lesson': next_lesson,
        })

    total_lessons_completed = LessonProgress.objects.filter(
        user=request.user,
        completed=True
    ).count()

    total_enrolled = enrollments.count()
    in_progress_courses_count = max(0, total_enrolled - total_completed_courses)
    overall_completion_rate = int((total_completed_courses / total_enrolled) * 100) if total_enrolled > 0 else 0

    last_lesson_progress = (
        LessonProgress.objects.filter(user=request.user, completed=True, completed_at__isnull=False)
        .select_related('lesson', 'lesson__course')
        .order_by('-completed_at')
        .first()
    )
    latest_enrollment = enrollments.first()

    context = {
        'enrolled_data': enrolled_data,
        'total_enrolled': total_enrolled,
        'completed_courses_count': total_completed_courses,
        'in_progress_courses_count': in_progress_courses_count,
        'overall_completion_rate': overall_completion_rate,
        'total_lessons_completed': total_lessons_completed,
        'last_lesson_progress': last_lesson_progress,
        'latest_enrollment': latest_enrollment,
    }
    return render(request, 'portal/dashboard.html', context)


@login_required
def my_learning_view(request):
    enrollments = Enrollment.objects.filter(user=request.user).select_related('course')

    enrolled_data = []
    for enr in enrollments:
        total_lessons = enr.course.lessons.count()
        completed_lessons = LessonProgress.objects.filter(
            user=request.user,
            lesson__course=enr.course,
            completed=True
        ).count()
        percentage = int((completed_lessons / total_lessons) * 100) if total_lessons > 0 else 0

        first_uncompleted = enr.course.lessons.exclude(
            progress_records__user=request.user,
            progress_records__completed=True
        ).order_by('order').first()
        next_lesson = first_uncompleted or enr.course.lessons.order_by('order').first()

        enrolled_data.append({
            'course': enr.course,
            'enrollment': enr,
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'percentage': percentage,
            'next_lesson': next_lesson,
        })

    return render(request, 'portal/my_learning.html', {
        'enrolled_data': enrolled_data,
    })


# ==========================================
# Lessons & Progress Views
# ==========================================

@login_required
def lesson_detail(request, course_id, lesson_id):
    course = get_object_or_404(Course, pk=course_id)

    # Enrollment check: protect learning content
    is_enrolled = Enrollment.objects.filter(user=request.user, course=course).exists()
    if not is_enrolled:
        messages.warning(request, "Please enroll in this course to access its learning content.")
        return redirect('course_detail', pk=course.pk)

    lesson = get_object_or_404(Lesson, pk=lesson_id, course=course)
    all_lessons = list(course.lessons.all().order_by('order'))

    # Calculate previous and next lessons
    prev_lesson = None
    next_lesson = None
    curr_idx = -1
    for idx, l in enumerate(all_lessons):
        if l.pk == lesson.pk:
            curr_idx = idx
            break

    if curr_idx > 0:
        prev_lesson = all_lessons[curr_idx - 1]
    if curr_idx < len(all_lessons) - 1:
        next_lesson = all_lessons[curr_idx + 1]

    # Current lesson completion status
    progress = LessonProgress.objects.filter(user=request.user, lesson=lesson).first()
    is_completed = progress.completed if progress else False

    # Completed lesson IDs for curriculum checklist sidebar
    completed_lesson_ids = set(
        LessonProgress.objects.filter(
            user=request.user,
            lesson__course=course,
            completed=True
        ).values_list('lesson_id', flat=True)
    )

    total_lessons = len(all_lessons)
    progress_percentage = int((len(completed_lesson_ids) / total_lessons) * 100) if total_lessons > 0 else 0
    is_course_completed = total_lessons > 0 and len(completed_lesson_ids) == total_lessons
    next_incomplete_course = _get_next_incomplete_course(request.user, course) if is_course_completed else None

    return render(request, 'portal/lesson_detail.html', {
        'course': course,
        'lesson': lesson,
        'all_lessons': all_lessons,
        'prev_lesson': prev_lesson,
        'next_lesson': next_lesson,
        'is_completed': is_completed,
        'completed_lesson_ids': completed_lesson_ids,
        'progress_percentage': progress_percentage,
        'is_course_completed': is_course_completed,
        'next_incomplete_course': next_incomplete_course,
    })


@login_required
def toggle_lesson_progress(request, course_id, lesson_id):
    if request.method != 'POST':
        return redirect('lesson_detail', course_id=course_id, lesson_id=lesson_id)

    course = get_object_or_404(Course, pk=course_id)

    # Enrollment verification
    enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
    if not enrollment:
        messages.error(request, "You are not enrolled in this course.")
        return redirect('course_detail', pk=course.pk)

    lesson = get_object_or_404(Lesson, pk=lesson_id, course=course)
    progress, _ = LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)

    progress.completed = not progress.completed
    progress.completed_at = timezone.now() if progress.completed else None
    progress.save()

    # Recalculate course overall completion
    total_lessons = course.lessons.count()
    completed_count = LessonProgress.objects.filter(
        user=request.user,
        lesson__course=course,
        completed=True
    ).count()

    if total_lessons > 0 and completed_count == total_lessons:
        enrollment.completed = True
        enrollment.save(update_fields=['completed'])
        messages.success(request, "Congratulations! You've successfully completed this course.")
    else:
        if enrollment.completed:
            enrollment.completed = False
            enrollment.save(update_fields=['completed'])
        if progress.completed:
            messages.success(request, f"Marked '{lesson.title}' as completed.")
        else:
            messages.info(request, f"Marked '{lesson.title}' as incomplete.")

    return redirect('lesson_detail', course_id=course.pk, lesson_id=lesson.pk)


# ==========================================
# Course Feedback Views
# ==========================================

@login_required
def submit_feedback(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    # Restrict feedback to enrolled students
    is_enrolled = Enrollment.objects.filter(user=request.user, course=course).exists()
    if not is_enrolled:
        messages.warning(request, "Only enrolled students can submit course feedback.")
        return redirect('course_detail', pk=course.pk)

    existing_feedback = Feedback.objects.filter(user=request.user, course=course).first()

    if request.method == 'POST':
        form = FeedbackForm(request.POST, instance=existing_feedback)
        if form.is_valid():
            fb = form.save(commit=False)
            fb.user = request.user
            fb.course = course
            fb.save()
            messages.success(request, "Thank you! Your feedback has been recorded.")
            return redirect('course_detail', pk=course.pk)
        else:
            messages.error(request, "Please check the rating and comments provided.")
    else:
        form = FeedbackForm(instance=existing_feedback)

    return render(request, 'portal/submit_feedback.html', {
        'course': course,
        'form': form,
        'existing_feedback': existing_feedback,
    })
