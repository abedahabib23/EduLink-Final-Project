from django.shortcuts import render
from .models import Course,Enrollment,Lesson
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
    completed = []   
    percent = 0
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
        if enrollment:
            percent = progress(enrollment)
            completed = enrollment.completed_lessons.all()  
    return render(request, 'courses/detail.html', {
        'course': course,
        'lessons': lessons,
        'enrollment': enrollment,
        'percent': percent,
        'completed': completed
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

@login_required
@student_required
def lesson_detail(request):
    lesson_id = request.GET.get('id')
    lesson = Lesson.objects.get(id=lesson_id)
    course = lesson.course

    enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
    if not enrollment:
        return redirect('/courses/detail/?id=' + str(course.id))

    previous_lesson = course.lessons.filter(order__lt=lesson.order).last()
    next_lesson = course.lessons.filter(order__gt=lesson.order).first()
    is_completed = lesson in enrollment.completed_lessons.all()

    return render(request, 'courses/lesson.html', {
        'lesson': lesson,
        'course': course,
        'previous_lesson': previous_lesson,
        'next_lesson': next_lesson,
        'is_completed': is_completed,
        'percent': progress(enrollment),
    })

@login_required
@student_required
def complete_lesson(request):
    if request.method == 'POST':
        lesson_id = request.POST.get('lesson_id')
        lesson = Lesson.objects.get(id=lesson_id)
        enrollment = Enrollment.objects.filter(student=request.user, course=lesson.course).first()
        if enrollment:
            enrollment.completed_lessons.add(lesson)
        return redirect('/lessons/?id=' + lesson_id)
    return redirect('index')

@login_required
@student_required
def my_courses(request):
    enrollments = Enrollment.objects.filter(student=request.user)
    items = []
    for enrollment in enrollments:
        items.append({
            'course': enrollment.course,
            'percent': progress(enrollment),
        })
    return render(request, 'courses/my_courses.html', {'items': items})
