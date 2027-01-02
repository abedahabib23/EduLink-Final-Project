from django.shortcuts import render
from .forms import RegisterForm, StudentProfileForm, TutorProfileForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.shortcuts import redirect
from django.contrib.auth.models import User
from django.contrib.auth import logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages

# Create your views here.

def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Welcome ' + user.username + ', your account was created')
        return redirect('home')
    return render(request, 'accounts/register.html', {'form': form})

def home(request):
    user = request.user
    if user.is_authenticated and hasattr(user, 'profile'):
        if user.profile.is_student:
            return redirect('student_dashboard')
        if user.profile.is_tutor and user.profile.is_approved:
            return redirect('tutor_dashboard')
    return render(request, 'home.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have logged out')
    return redirect('login_form')

def login_form(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Welcome back ' + user.username)
            return redirect(request.GET.get('next') or 'home')
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def profile(request):
    if not hasattr(request.user, 'profile'):
        return redirect('home')
    profile = request.user.profile
    if profile.is_tutor:
        form = TutorProfileForm(request.POST or None, request.FILES or None, instance=profile)
    else:
        form = StudentProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated')
        return redirect('profile')
    return render(request, 'accounts/profile.html', {'form': form, 'profile': profile})
