from django.urls import path
from . import views

urlpatterns = [
    path('tutor/slots/', views.my_slots, name='my_slots'),
    path('tutor/slots/new/', views.slot_create, name='slot_create'),
    path('tutor/slots/edit/', views.slot_edit, name='slot_edit'),
    path('tutor/slots/delete/', views.slot_delete, name='slot_delete'),
    path('tutors/', views.tutors, name='tutors'),
    path('tutors/detail/', views.tutor_detail, name='tutor_detail'),
]