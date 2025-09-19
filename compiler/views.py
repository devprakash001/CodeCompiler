from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Submission, ContactMessage
from .docker_utils import execute_code
import time
import json
import docker
import os

def home(request):
    return render(request, 'compiler/home.html')

def about(request):
    return render(request, 'compiler/about.html')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )
        
        messages.success(request, 'Your message has been sent successfully!')
        return redirect('contact')
    
    return render(request, 'compiler/contact.html')

@login_required
def editor(request, submission_id=None):
    submission = None
    if submission_id:
        submission = get_object_or_404(Submission, id=submission_id, user=request.user)
    return render(request, 'compiler/editor.html', {'submission': submission})

@login_required
def save_code(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        title = data.get('title')
        language = data.get('language')
        code = data.get('code')
        submission_id = data.get('submission_id')
        
        if submission_id:
            submission = get_object_or_404(Submission, id=submission_id, user=request.user)
            submission.title = title
            submission.language = language
            submission.code = code
            submission.save()
        else:
            submission = Submission.objects.create(
                user=request.user,
                title=title,
                language=language,
                code=code
            )
        
        return JsonResponse({
            'success': True,
            'submission_id': submission.id
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def execute_code_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        language = data.get('language')
        code = data.get('code')
        submission_id = data.get('submission_id')
        
        status, output, execution_time, container_name = execute_code(code, language)
        
        if status == 'completed':
            if submission_id:
                submission = get_object_or_404(Submission, id=submission_id, user=request.user)
                submission.code = code
                submission.save()
            else:
                submission = Submission.objects.create(
                    user=request.user,
                    title='Untitled',
                    language=language,
                    code=code
                )
            
            return JsonResponse({
                'success': True,
                'output': output,
                'execution_time': execution_time,
                'submission_id': submission.id
            })
        else:
            return JsonResponse({
                'success': False,
                'error': output
            })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def submissions(request):
    user_submissions = Submission.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'compiler/submissions.html', {'submissions': user_submissions})

@login_required
def delete_submission(request, submission_id):
    if request.method == 'POST':
        submission = get_object_or_404(Submission, id=submission_id, user=request.user)
        submission.delete()
        return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def view_submission(request, submission_id):
    submission = get_object_or_404(Submission, id=submission_id, user=request.user)
    return render(request, 'compiler/view_submission.html', {
        'submission': submission,
        'code': submission.code,
        'language': submission.language,
        'title': submission.title
    })

@login_required
def edit_submission(request, submission_id):
    submission = get_object_or_404(Submission, id=submission_id, user=request.user)
    if request.method == 'POST':
        data = json.loads(request.body)
        submission.title = data.get('title', submission.title)
        submission.code = data.get('code', submission.code)
        submission.language = data.get('language', submission.language)
        submission.save()
        return JsonResponse({'success': True, 'id': submission.id})
    return render(request, 'compiler/editor.html', {
        'submission': submission,
        'code': submission.code,
        'language': submission.language,
        'title': submission.title
    }) 