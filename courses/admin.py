from django.contrib import admin
from .models import Category, Course, Lesson, Enrollment


class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'tutor', 'category', 'level', 'price', 'is_published', 'created_at']
    list_filter = ['category', 'level', 'is_published']
    search_fields = ['title', 'tutor__username']
    list_editable = ['is_published']


class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'order']
    list_filter = ['course']
    search_fields = ['title']


class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'enrolled_at']
    list_filter = ['course']
    search_fields = ['student__username', 'course__title']


admin.site.register(Category, CategoryAdmin)
admin.site.register(Course, CourseAdmin)
admin.site.register(Lesson, LessonAdmin)
admin.site.register(Enrollment, EnrollmentAdmin)
