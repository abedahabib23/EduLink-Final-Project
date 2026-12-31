from django.contrib import admin
from .models import AvailabilitySlot

class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ('tutor', 'date', 'start_time', 'end_time')
    list_filter = ('date', 'tutor')
    search_fields = ('tutor__username',)

admin.site.register(AvailabilitySlot, AvailabilitySlotAdmin)