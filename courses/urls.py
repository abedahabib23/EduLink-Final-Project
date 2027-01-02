from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    path('courses/', views.index, name='index'),
    path('courses/detail/', views.course_detail, name='course_detail'),
    path('courses/enroll/', views.enroll, name='enroll'),
    path('lessons/', views.lesson_detail, name='lesson_detail'),
    path('lessons/complete/', views.complete_lesson, name='complete_lesson'),
    path('my-courses/', views.my_courses, name='my_courses'),
    path('favorites/', views.favorites, name='favorites'),
    path('favorites/toggle/', views.toggle_favorite, name='toggle_favorite'),
    path('tutor/courses/', views.tutor_courses, name='tutor_courses'),
    path('tutor/courses/new/', views.course_create, name='course_create'),
    path('tutor/courses/edit/', views.course_edit, name='course_edit'),
    path('tutor/courses/delete/', views.course_delete, name='course_delete'),
    path('tutor/courses/lessons/', views.course_lessons, name='course_lessons'),
    path('tutor/lessons/new/', views.lesson_create, name='lesson_create'),
    path('tutor/lessons/edit/', views.lesson_edit, name='lesson_edit'),
    path('tutor/lessons/delete/', views.lesson_delete, name='lesson_delete'),
    path('api/courses/', api_views.course_list, name='api_courses'),
    path('api/courses/<int:id>/', api_views.course_detail, name='api_course_detail'),
]