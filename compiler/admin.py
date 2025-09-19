from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import Submission, ContactMessage
from django.urls import path
from django.shortcuts import render
from django.db.models import Count, Q
from django.contrib import messages
from django.http import HttpResponseRedirect

class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'language', 'created_at')
    list_filter = ('language', 'created_at')
    search_fields = ('title', 'user__username')
    readonly_fields = ('created_at', 'updated_at')
    actions = ['delete_selected']

class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'name', 'email', 'created_at', 'is_read', 'message_preview')
    list_filter = ('is_read', 'created_at')
    search_fields = ('subject', 'name', 'email', 'message')
    readonly_fields = ('created_at',)
    actions = ['mark_as_read', 'mark_as_unread', 'delete_selected']

    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_preview.short_description = 'Message Preview'

    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
        messages.success(request, f"{queryset.count()} messages marked as read.")
    mark_as_read.short_description = "Mark selected messages as read"

    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
        messages.success(request, f"{queryset.count()} messages marked as unread.")
    mark_as_unread.short_description = "Mark selected messages as unread"

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'date_joined', 'last_login')
    list_filter = ('is_staff', 'is_active', 'date_joined', 'last_login')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    actions = ['activate_users', 'deactivate_users', 'delete_selected']

    def activate_users(self, request, queryset):
        queryset.update(is_active=True)
        messages.success(request, f"{queryset.count()} users activated.")
    activate_users.short_description = "Activate selected users"

    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)
        messages.success(request, f"{queryset.count()} users deactivated.")
    deactivate_users.short_description = "Deactivate selected users"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('dashboard/', self.admin_site.admin_view(self.dashboard), name='admin-dashboard'),
        ]
        return custom_urls + urls

    def dashboard(self, request):
        # Get recent messages
        recent_messages = ContactMessage.objects.order_by('-created_at')[:5]
        
        # Get recent users
        recent_users = User.objects.order_by('-date_joined')[:5]
        
        # Get statistics
        total_users = User.objects.count()
        active_users = User.objects.filter(is_active=True).count()
        inactive_users = User.objects.filter(is_active=False).count()
        total_messages = ContactMessage.objects.count()
        unread_messages = ContactMessage.objects.filter(is_read=False).count()
        total_submissions = Submission.objects.count()

        context = {
            'recent_messages': recent_messages,
            'recent_users': recent_users,
            'total_users': total_users,
            'active_users': active_users,
            'inactive_users': inactive_users,
            'total_messages': total_messages,
            'unread_messages': unread_messages,
            'total_submissions': total_submissions,
            **self.admin_site.each_context(request),
        }
        return render(request, 'admin/base_site.html', context)

# Unregister the default User admin
admin.site.unregister(User)

# Register our custom admin classes
admin.site.register(User, CustomUserAdmin)
admin.site.register(Submission, SubmissionAdmin)
admin.site.register(ContactMessage, ContactMessageAdmin) 