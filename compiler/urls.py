from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('editor/', views.editor, name='editor'),
    path('editor/<int:submission_id>/', views.editor, name='editor'),
    path('save-code/', views.save_code, name='save_code'),
    path('execute-code/', views.execute_code_view, name='execute_code'),
    path('submissions/', views.submissions, name='submissions'),
    path('delete-submission/<int:submission_id>/', views.delete_submission, name='delete_submission'),
    path('view-submission/<int:submission_id>/', views.view_submission, name='view_submission'),
    path('edit-submission/<int:submission_id>/', views.edit_submission, name='edit_submission'),
] 