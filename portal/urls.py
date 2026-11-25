from django.urls import path
from . import views

urlpatterns = [
    # Public Pages
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('courses/', views.course_list, name='course_list'),
    path('courses/<int:pk>/', views.course_detail, name='course_detail'),

    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Student Experience & Enrollment
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('my-learning/', views.my_learning_view, name='my_learning'),
    path('courses/<int:pk>/enroll/', views.enroll_course, name='enroll_course'),

    # Lessons & Progress Tracking
    path('courses/<int:course_id>/lessons/<int:lesson_id>/', views.lesson_detail, name='lesson_detail'),
    path('courses/<int:course_id>/lessons/<int:lesson_id>/toggle/', views.toggle_lesson_progress, name='toggle_lesson_progress'),

    # Course Feedback
    path('courses/<int:course_id>/feedback/', views.submit_feedback, name='submit_feedback'),
]
