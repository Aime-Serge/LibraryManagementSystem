from datetime import timedelta
from django.utils import timezone
from django.db import transaction
from django.conf import settings
from rest_framework import serializers
from books.models import Book
from reservations.models import Reservation
from .models import Loan


class LoanSerializer(serializers.ModelSerializer):
    book_title = serializers.ReadOnlyField(source='book.title')

    class Meta:
        model = Loan
        fields = [
            'id',
            'user',
            'book',
            'book_title',
            'borrowed_at',
            'due_at',
            'returned_at',
            'status',
            'is_renewed',
        ]
        read_only_fields = [
            'id',
            'borrowed_at',
            'returned_at',
            'is_renewed',
        ]


class BorrowBookSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()

    def validate(self, data):
        user = self.context['request'].user
        try:
            book = Book.objects.get(id=data['book_id'])
        except Book.DoesNotExist:
            raise serializers.ValidationError("Book not found.")

        # Check for fulfilled reservation
        has_fulfilled_reservation = Reservation.objects.filter(
            user=user,
            book=book,
            status='fulfilled'
        ).exists()

        if book.copies_available < 1 and not has_fulfilled_reservation:
            raise serializers.ValidationError("No copies available.")

        if Loan.objects.filter(
            user=user,
            book=book,
            status='borrowed'
        ).exists():
            raise serializers.ValidationError(
                "You already borrowed this book."
            )

        # Check borrowing limits
        user_role = user.role
        if user_role in settings.BORROWING_LIMITS:
            borrowed_books_count = Loan.objects.filter(user=user, status='borrowed').count()
            if borrowed_books_count >= settings.BORROWING_LIMITS[user_role]:
                raise serializers.ValidationError(
                    f"You have reached your borrowing limit of {settings.BORROWING_LIMITS[user_role]} books."
                )

        data['book'] = book
        data['has_fulfilled_reservation'] = has_fulfilled_reservation
        return data

    def create(self, validated_data):
        user = self.context['request'].user
        book = validated_data['book']
        has_fulfilled_reservation = validated_data['has_fulfilled_reservation']

        with transaction.atomic():
            # Lock the book row for update
            book = Book.objects.select_for_update().get(id=book.id)

            if has_fulfilled_reservation:
                reservation = Reservation.objects.get(user=user, book=book, status='fulfilled')
                # The book copy was held for the user, so no change in copies_available
                reservation.status = 'completed' 
                reservation.save()
            else:
                if book.copies_available < 1:
                    raise serializers.ValidationError("No copies available for this book.")
                book.copies_available -= 1
                book.save()

            loan = Loan.objects.create(
                user=user,
                book=book,
                status='borrowed'
            )
        return loan

    def update(self, instance, validated_data):
        pass
