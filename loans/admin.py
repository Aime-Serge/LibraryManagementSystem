

# Register your models here.
from django.contrib import admin
from .models import Loan

@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'status', 'borrowed_at', 'due_date')
    list_filter = ('status',)
