from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from .models import UserProfile
from compiler.models import CodeSubmission, CodeExecution

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def profile_view(request):
    submissions = CodeSubmission.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'users/profile.html', {'submissions': submissions})

def is_admin(user):
    return user.is_authenticated and user.profile.is_admin

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    users = User.objects.all()
    executions = CodeExecution.objects.all().order_by('-created_at')[:50]
    context = {
        'users': users,
        'executions': executions,
    }
    return render(request, 'users/admin_dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def user_management(request):
    users = User.objects.all()
    return render(request, 'users/user_management.html', {'users': users}) 