from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import Course
from .serializers import CourseSerializer, CourseDetailSerializer


@api_view(['GET'])
@permission_classes([AllowAny])
def course_list(request):
    courses = Course.objects.filter(is_published=True, tutor__profile__is_approved=True)
    serializer = CourseSerializer(courses, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def course_detail(request, id):
    try:
        course = Course.objects.get(id=id, is_published=True, tutor__profile__is_approved=True)
    except Course.DoesNotExist:
        return Response({'detail': 'Course not found'}, status=404)
    serializer = CourseDetailSerializer(course)
    return Response(serializer.data)
