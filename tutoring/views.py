from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from accounts.decorators import student_required, tutor_required
from .models import AvailabilitySlot, Booking, Review
from .forms import SlotForm, ReviewForm
from accounts.choices import Role
from .choices import Status
from django.contrib.auth.models import User
from django.db.models import Avg
from courses.models import Course, Enrollment
from courses.views import progress



def check_slot(form, tutor, slot_id=None):
    date = form.cleaned_data['date']
    start_time = form.cleaned_data['start_time']
    end_time = form.cleaned_data['end_time']
    now = timezone.localtime()

    if end_time <= start_time:
        form.add_error('end_time', 'End time must be after start time')
    elif date < now.date() or (date == now.date() and start_time <= now.time()):
        form.add_error('date', 'You cannot add a slot in the past')
    else:
        other_slots = AvailabilitySlot.objects.filter(tutor=tutor, date=date).exclude(id=slot_id)
        for other in other_slots:
            ends_before = end_time <= other.start_time
            starts_after = start_time >= other.end_time
            if not (ends_before or starts_after):
                form.add_error(None, 'This slot overlaps with another slot you have')
                break


@login_required
@tutor_required
def slot_create(request):
    form = SlotForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        check_slot(form, request.user)
        if not form.errors:
            slot = form.save(commit=False)
            slot.tutor = request.user
            slot.save()
            messages.success(request, 'Slot added')
            return redirect('my_slots')
    return render(request, 'tutoring/slot_form.html', {'form': form})


@login_required
@tutor_required
def slot_edit(request):
    slot_id = request.GET.get('id')
    slot = AvailabilitySlot.objects.get(id=slot_id, tutor=request.user)
    form = SlotForm(request.POST or None, instance=slot)
    if request.method == 'POST' and form.is_valid():
        check_slot(form, request.user, slot.id)
        if not form.errors:
            form.save()
            messages.success(request, 'Slot updated')
            return redirect('my_slots')
    return render(request, 'tutoring/slot_form.html', {'form': form})

@login_required
@tutor_required
def my_slots(request):
    today = timezone.localdate()
    slots = AvailabilitySlot.objects.filter(tutor=request.user, date__gte=today)
    return render(request, 'tutoring/my_slots.html', {'slots': slots})


@login_required
@tutor_required
def slot_delete(request):
    if request.method == 'POST':
        slot_id = request.POST.get('slot_id')
        slot = AvailabilitySlot.objects.get(id=slot_id, tutor=request.user)
        slot.delete()
        messages.success(request, 'Slot deleted')
    return redirect('my_slots')


def tutors(request):
    tutors = User.objects.filter(profile__role=Role.TUTOR, profile__is_approved=True)
    return render(request, 'tutoring/tutors.html', {'tutors': tutors})


def tutor_detail(request):
    tutor_id = request.GET.get('id')
    tutor = User.objects.get(id=tutor_id, profile__role=Role.TUTOR, profile__is_approved=True)
    now = timezone.localtime()
    slots = AvailabilitySlot.objects.filter(tutor=tutor, date__gte=now.date()).exclude(bookings__status__in=[Status.PENDING, Status.CONFIRMED])
    available_slots = []
    for slot in slots:
        if slot.date > now.date() or slot.start_time > now.time():
            available_slots.append(slot)
    reviews = Review.objects.filter(booking__slot__tutor=tutor)
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']        
    return render(request, 'tutoring/tutor_detail.html', {'tutor': tutor, 'slots': available_slots, 'reviews': reviews, 'avg_rating': avg_rating})


def slot_started(slot):
    now = timezone.localtime()
    return slot.date < now.date() or (slot.date == now.date() and slot.start_time <= now.time())


def slot_ended(slot):
    now = timezone.localtime()
    return slot.date < now.date() or (slot.date == now.date() and slot.end_time <= now.time())


@login_required
@student_required
def book_slot(request):
    if request.method == 'POST':
        slot_id = request.POST.get('slot_id')
        note = request.POST.get('note', '')
        slot = AvailabilitySlot.objects.get(id=slot_id, tutor__profile__is_approved=True)
        if slot_started(slot):
            messages.error(request, 'This slot has already started')
        elif Booking.objects.filter(slot=slot, status__in=[Status.PENDING, Status.CONFIRMED]):
            messages.error(request, 'This slot is already booked')
        else:
            Booking.objects.create(student=request.user, slot=slot, note=note)
            messages.success(request, 'Your booking was sent to the tutor')
            return redirect('my_bookings')
        return redirect('/tutors/detail/?id=' + str(slot.tutor.id))
    return redirect('tutors')


@login_required
@student_required
def my_bookings(request):
    bookings = Booking.objects.filter(student=request.user)
    return render(request, 'tutoring/my_bookings.html', {'bookings': bookings})


@login_required
@student_required
def cancel_booking(request):
    if request.method == 'POST':
        booking_id = request.POST.get('booking_id')
        booking = Booking.objects.get(id=booking_id, student=request.user)
        if booking.status in [Status.PENDING, Status.CONFIRMED] and not slot_started(booking.slot):
            booking.status = Status.CANCELLED
            booking.save()
            messages.success(request, 'Booking cancelled')
        else:
            messages.error(request, 'You cannot cancel this booking')
    return redirect('my_bookings')


@login_required
@tutor_required
def tutor_bookings(request):
    bookings = Booking.objects.filter(slot__tutor=request.user)
    return render(request, 'tutoring/tutor_bookings.html', {'bookings': bookings})


@login_required
@tutor_required
def update_booking(request):
    if request.method == 'POST':
        booking_id = request.POST.get('booking_id')
        action = request.POST.get('action')
        booking = Booking.objects.get(id=booking_id, slot__tutor=request.user)
        if action == 'confirm' and booking.status == Status.PENDING and not slot_started(booking.slot):
            booking.status = Status.CONFIRMED
        elif action == 'cancel' and booking.status in [Status.PENDING, Status.CONFIRMED] and not slot_started(booking.slot):
            booking.status = Status.CANCELLED
        elif action == 'done' and booking.status == Status.CONFIRMED and slot_ended(booking.slot):
            booking.status = Status.DONE
        else:
            messages.error(request, 'You cannot do this on this booking')
            return redirect('tutor_bookings')
        booking.save()
        messages.success(request, 'Booking updated')
    return redirect('tutor_bookings')


@login_required
@student_required
def add_review(request):
    booking_id = request.GET.get('id')
    booking = Booking.objects.get(id=booking_id, student=request.user, status=Status.DONE)
    if Review.objects.filter(booking=booking):
        messages.error(request, 'You already reviewed this session')
        return redirect('my_bookings')
    form = ReviewForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        review = form.save(commit=False)
        review.booking = booking
        review.save()
        messages.success(request, 'Thanks for your review')
        return redirect('my_bookings')
    return render(request, 'tutoring/review_form.html', {'form': form, 'booking': booking})


@login_required
@tutor_required
def tutor_dashboard(request):
    courses_count = Course.objects.filter(tutor=request.user).count()
    bookings = Booking.objects.filter(slot__tutor=request.user)
    bookings_count = bookings.count()
    pending_count = bookings.filter(status=Status.PENDING).count()
    done_count = bookings.filter(status=Status.DONE).count()
    reviews = Review.objects.filter(booking__slot__tutor=request.user)
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
    pending_bookings = bookings.filter(status=Status.PENDING)[:5]
    upcoming = bookings.filter(status=Status.CONFIRMED, slot__date__gte=timezone.localdate()).order_by('slot__date', 'slot__start_time')[:5]
    latest_reviews = reviews[:3]
    return render(request, 'tutoring/tutor_dashboard.html', {
        'courses_count': courses_count,
        'bookings_count': bookings_count,
        'pending_count': pending_count,
        'done_count': done_count,
        'reviews_count': reviews.count(),
        'avg_rating': avg_rating,
        'pending_bookings': pending_bookings,
        'upcoming': upcoming,
        'latest_reviews': latest_reviews,
    })


@login_required
@student_required
def student_dashboard(request):
    today = timezone.localdate()
    bookings = Booking.objects.filter(student=request.user)
    upcoming = bookings.filter(status__in=[Status.PENDING, Status.CONFIRMED], slot__date__gte=today).order_by('slot__date', 'slot__start_time')[:5]
    to_review = bookings.filter(status=Status.DONE, review__isnull=True)
    enrollments = Enrollment.objects.filter(student=request.user)
    items = []
    for enrollment in enrollments[:4]:
        items.append({
            'course': enrollment.course,
            'percent': progress(enrollment),
        })
    return render(request, 'tutoring/student_dashboard.html', {
        'upcoming': upcoming,
        'to_review': to_review,
        'items': items,
        'courses_count': enrollments.count(),
        'bookings_count': bookings.count(),
        'done_count': bookings.filter(status=Status.DONE).count(),
    })