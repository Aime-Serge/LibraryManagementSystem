from django.contrib import admin
from .models import Reservation

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'status', 'created_at', 'fulfilled_at', 'cancelled_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'book__title')
