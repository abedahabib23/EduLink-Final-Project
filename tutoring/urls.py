from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    path('tutor/slots/', views.my_slots, name='my_slots'),
    path('tutor/slots/new/', views.slot_create, name='slot_create'),
    path('tutor/slots/edit/', views.slot_edit, name='slot_edit'),
    path('tutor/slots/delete/', views.slot_delete, name='slot_delete'),
    path('tutors/', views.tutors, name='tutors'),
    path('tutors/detail/', views.tutor_detail, name='tutor_detail'),
    path('bookings/', views.my_bookings, name='my_bookings'),
    path('bookings/new/', views.book_slot, name='book_slot'),
    path('bookings/cancel/', views.cancel_booking, name='cancel_booking'),
    path('tutor/bookings/', views.tutor_bookings, name='tutor_bookings'),
    path('tutor/bookings/update/', views.update_booking, name='update_booking'),
    path('bookings/review/', views.add_review, name='add_review'),
    path('tutor/dashboard/', views.tutor_dashboard, name='tutor_dashboard'),
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('api/bookings/', api_views.booking_list, name='api_bookings'),
]