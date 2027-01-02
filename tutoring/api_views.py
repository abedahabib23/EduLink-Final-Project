from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from accounts.permissions import IsStudent
from .models import AvailabilitySlot, Booking
from .choices import Status
from .views import slot_started
from .serializers import BookingSerializer, BookingCreateSerializer


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated, IsStudent])
def booking_list(request):
    if request.method == 'GET':
        bookings = Booking.objects.filter(student=request.user)
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data)

    serializer = BookingCreateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=400)
    slot_id = serializer.validated_data['slot_id']
    note = serializer.validated_data.get('note', '')
    try:
        slot = AvailabilitySlot.objects.get(id=slot_id, tutor__profile__is_approved=True)
    except AvailabilitySlot.DoesNotExist:
        return Response({'detail': 'Slot not found'}, status=404)
    if slot_started(slot):
        return Response({'detail': 'This slot has already started'}, status=400)
    if Booking.objects.filter(slot=slot, status__in=[Status.PENDING, Status.CONFIRMED]):
        return Response({'detail': 'This slot is already booked'}, status=400)
    booking = Booking.objects.create(student=request.user, slot=slot, note=note)
    return Response(BookingSerializer(booking).data, status=201)
