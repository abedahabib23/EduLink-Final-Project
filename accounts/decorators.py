from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from .choices import Role


def student_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.profile.role != Role.STUDENT:
            messages.error(request, 'Only students can do this')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


def tutor_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.profile.role != Role.TUTOR or not request.user.profile.is_approved:
            messages.error(request, 'Only approved tutors can do this')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper