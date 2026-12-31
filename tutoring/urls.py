from django.urls import path
from . import views

urlpatterns = [
    path('tutor/slots/new/', views.slot_create, name='slot_create'),
]