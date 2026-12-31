from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from accounts.decorators import tutor_required
from .models import AvailabilitySlot
from .forms import SlotForm


@login_required
@tutor_required
def slot_create(request):
    form = SlotForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        date = form.cleaned_data['date']
        start_time = form.cleaned_data['start_time']
        end_time = form.cleaned_data['end_time']
        now = timezone.localtime()

        if end_time <= start_time:
            form.add_error('end_time', 'End time must be after start time')
        elif date < now.date() or (date == now.date() and start_time <= now.time()):
            form.add_error('date', 'You cannot add a slot in the past')
        elif AvailabilitySlot.objects.filter(tutor=request.user, date=date, start_time__lt=end_time, end_time__gt=start_time):
            form.add_error(None, 'This slot overlaps with another slot you have')
        else:
            slot = form.save(commit=False)
            slot.tutor = request.user
            slot.save()
            messages.success(request, 'Slot added')
            return redirect('slot_create')
    return render(request, 'tutoring/slot_form.html', {'form': form})