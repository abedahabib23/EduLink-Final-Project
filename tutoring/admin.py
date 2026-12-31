from django.contrib import admin
from .models import AvailabilitySlot, Booking

class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ('tutor', 'date', 'start_time', 'end_time')
    list_filter = ('date', 'tutor')
    search_fields = ('tutor__username',)

class BookingAdmin(admin.ModelAdmin):
    list_display = ('student', 'slot', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('student__username', 'slot__tutor__username')

admin.site.register(AvailabilitySlot, AvailabilitySlotAdmin)
admin.site.register(Booking, BookingAdmin)