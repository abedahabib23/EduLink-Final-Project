from django.contrib import admin
from .models import Profile
# Register your models here.
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_approved', 'specialization', 'hourly_rate', 'last_activity', 'created_at')
    list_filter = ('role', 'is_approved')
    search_fields = ('user__username', 'user__email', 'specialization')
    list_editable = ['is_approved']
    actions = ['approve_tutors']


admin.site.register(Profile, ProfileAdmin)    
