from django.shortcuts import render
from .models import Course,Enrollment,Lesson,Category
from django.contrib.auth.decorators import login_required
from accounts.decorators import student_required,tutor_required
from django.shortcuts import redirect
from .forms import CourseForm,LessonForm
from .choices import Level
from django.core.paginator import Paginator
from django.contrib import messages
# Create your views here.

def progress(enrollment):
    total = enrollment.course.lessons.count()
    if total == 0:
        return 0
    done = enrollment.completed_lessons.count()
    return int(done / total * 100)

def index(request):
    courses = Course.objects.filter(is_published=True, tutor__profile__is_approved=True)

    q = request.GET.get('q', '')
    category = request.GET.get('category', '')
    level = request.GET.get('level', '')

    if q:
        courses = courses.filter(title__icontains=q)
    if category:
        courses = courses.filter(category__id=category)
    if level:
        courses = courses.filter(level=level)

    paginator = Paginator(courses, 6)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'courses/index.html', {
        'page': page,
        'categories': Category.objects.all(),
        'levels': Level.choices,
        'q': q,
        'category': category,
        'level': level,
    })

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
        'completed': completed,
        'is_favorite': course.id in request.session.get('favorites', [])
    })

@login_required
@student_required
def enroll(request):
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        course = Course.objects.get(id=course_id, is_published=True, tutor__profile__is_approved=True)
        if not Enrollment.objects.filter(student=request.user, course=course):
            Enrollment.objects.create(student=request.user, course=course)
            messages.success(request, 'You enrolled in ' + course.title)
        else:
            messages.error(request, 'You are already enrolled in this course')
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
            messages.success(request, 'Lesson marked as completed')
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


@login_required
@tutor_required
def tutor_courses(request):
    courses = Course.objects.filter(tutor=request.user)
    return render(request, 'courses/tutor_courses.html', {'courses': courses})


@login_required
@tutor_required
def course_create(request):
    form = CourseForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        course = form.save(commit=False)
        course.tutor = request.user
        course.save()
        messages.success(request, 'Course created')
        return redirect('tutor_courses')
    return render(request, 'courses/course_form.html', {'form': form})

@login_required
@tutor_required
def course_edit(request):
    course_id = request.GET.get('id')
    course = Course.objects.get(id=course_id, tutor=request.user)
    form = CourseForm(request.POST or None, request.FILES or None, instance=course)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Course updated')
        return redirect('tutor_courses')
    return render(request, 'courses/course_form.html', {'form': form})


@login_required
@tutor_required
def course_delete(request):
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        course = Course.objects.get(id=course_id, tutor=request.user)
        course.delete()
        messages.success(request, 'Course deleted')
    return redirect('tutor_courses')


@login_required
@tutor_required
def course_lessons(request):
    course_id = request.GET.get('id')
    course = Course.objects.get(id=course_id, tutor=request.user)
    lessons = course.lessons.all()
    return render(request, 'courses/course_lessons.html', {'course': course, 'lessons': lessons})


@login_required
@tutor_required
def lesson_create(request):
    course_id = request.GET.get('course')
    course = Course.objects.get(id=course_id, tutor=request.user)
    form = LessonForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        lesson = form.save(commit=False)
        lesson.course = course
        lesson.save()
        messages.success(request, 'Lesson added')
        return redirect('/tutor/courses/lessons/?id=' + str(course.id))
    return render(request, 'courses/lesson_form.html', {'form': form, 'course': course})


@login_required
@tutor_required
def lesson_edit(request):
    lesson_id = request.GET.get('id')
    lesson = Lesson.objects.get(id=lesson_id, course__tutor=request.user)
    form = LessonForm(request.POST or None, instance=lesson)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Lesson updated')
        return redirect('/tutor/courses/lessons/?id=' + str(lesson.course.id))
    return render(request, 'courses/lesson_form.html', {'form': form, 'course': lesson.course})


@login_required
@tutor_required
def lesson_delete(request):
    if request.method == 'POST':
        lesson_id = request.POST.get('lesson_id')
        lesson = Lesson.objects.get(id=lesson_id, course__tutor=request.user)
        course_id = lesson.course.id
        lesson.delete()
        messages.success(request, 'Lesson deleted')
        return redirect('/tutor/courses/lessons/?id=' + str(course_id))
    return redirect('tutor_courses')

@login_required
@student_required
def toggle_favorite(request):
    if request.method == 'POST':
        course_id = int(request.POST.get('course_id'))
        favorites = request.session.get('favorites', [])
        if course_id in favorites:
            favorites.remove(course_id)
            messages.success(request, 'Removed from favorites')
        else:
            favorites.append(course_id)
            messages.success(request, 'Added to favorites')
        request.session['favorites'] = favorites
        return redirect('/courses/detail/?id=' + str(course_id))
    return redirect('index')

@login_required
@student_required
def favorites(request):
    ids = request.session.get('favorites', [])
    courses = Course.objects.filter(id__in=ids, is_published=True, tutor__profile__is_approved=True)
    return render(request, 'courses/favorites.html', {'courses': courses})
