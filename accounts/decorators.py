from functools import wraps
from django.shortcuts import redirect
from .choices import Role


def student_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.profile.role != Role.STUDENT:
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


def tutor_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.profile.role != Role.TUTOR or not request.user.profile.is_approved:
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper