from rest_framework import serializers
from .models import Course, Lesson


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'content', 'order']


class CourseSerializer(serializers.ModelSerializer):
    tutor = serializers.CharField(source='tutor.username', read_only=True)
    category = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'level', 'price', 'tutor', 'category', 'created_at']


class CourseDetailSerializer(CourseSerializer):
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'level', 'price', 'tutor', 'category', 'created_at', 'lessons']
