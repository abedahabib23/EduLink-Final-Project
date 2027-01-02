from rest_framework import serializers
from .models import Booking


class BookingSerializer(serializers.ModelSerializer):
    tutor = serializers.CharField(source='slot.tutor.username', read_only=True)
    date = serializers.DateField(source='slot.date', read_only=True)
    start_time = serializers.TimeField(source='slot.start_time', read_only=True)
    end_time = serializers.TimeField(source='slot.end_time', read_only=True)

    class Meta:
        model = Booking
        fields = ['id', 'tutor', 'date', 'start_time', 'end_time', 'status', 'note', 'created_at']


class BookingCreateSerializer(serializers.Serializer):
    slot_id = serializers.IntegerField()
    note = serializers.CharField(required=False, allow_blank=True)
