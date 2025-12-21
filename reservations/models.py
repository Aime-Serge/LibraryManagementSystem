from django.db import models
from django.conf import settings
from books.models import Book
from django.db.models import Q

class Reservation(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('fulfilled', 'Fulfilled'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'), # Added for when a fulfilled reservation leads to a loan
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reservations'
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='reservations'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        db_index=True
    )
    fulfilled_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)


    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'book'],
                condition=Q(status='pending'),
                name='unique_pending_reservation_per_user_book'
            )
        ]
        ordering = ['created_at']

    def __str__(self):
        return f"Reservation for '{self.book.title}' by {self.user.username} ({self.status})"