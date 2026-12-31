from django.shortcuts import render
from .models import Course,Enrollment
from django.contrib.auth.decorators import login_required
from accounts.decorators import student_required
from django.shortcuts import redirect
# Create your views here.

def progress(enrollment):
    total = enrollment.course.lessons.count()
    if total == 0:
        return 0
    done = enrollment.completed_lessons.count()
    return int(done / total * 100)

def index(request):
    courses = Course.objects.filter(is_published=True, tutor__profile__is_approved=True)
    return render(request, 'courses/index.html', {'courses': courses})

def course_detail(request):
    course_id = request.GET.get('id')
    course = Course.objects.get(id=course_id, is_published=True, tutor__profile__is_approved=True)
    lessons = course.lessons.all()

    enrollment = None
    percent = 0
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
        if enrollment:
            percent = progress(enrollment)
    return render(request, 'courses/detail.html', {
        'course': course,
        'lessons': lessons,
        'enrollment': enrollment,
        'percent': percent,
    })

@login_required
@student_required
def enroll(request):
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        course = Course.objects.get(id=course_id, is_published=True, tutor__profile__is_approved=True)
        if not Enrollment.objects.filter(student=request.user, course=course):
            Enrollment.objects.create(student=request.user, course=course)
        return redirect('/courses/detail/?id=' + course_id)
    return redirect('index')
