from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from accounts.decorators import tutor_required
from .models import AvailabilitySlot
from .forms import SlotForm
from accounts.choices import Role
from .choices import Status
from django.contrib.auth.models import User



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
    return render(request, 'tutoring/tutor_detail.html', {'tutor': tutor, 'slots': available_slots})