from django.shortcuts import render
from .models import Course
# Create your views here.

def index(request):
    courses = Course.objects.filter(is_published=True, tutor__profile__is_approved=True)
    return render(request, 'courses/index.html', {'courses': courses})

def course_detail(request):
    course_id = request.GET.get('id')
    course = Course.objects.get(id=course_id, is_published=True, tutor__profile__is_approved=True)
    lessons = course.lessons.all()
    return render(request, 'courses/detail.html', {'course': course, 'lessons': lessons})
