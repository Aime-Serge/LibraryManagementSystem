from datetime import timedelta
from django.utils import timezone
from django.db import transaction
from rest_framework import serializers
from books.models import Book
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
        ]
        read_only_fields = [
            'id',
            'borrowed_at',
            'returned_at',
        ]


class BorrowBookSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()

    def validate(self, data):
        user = self.context['request'].user
        try:
            book = Book.objects.get(id=data['book_id'])
        except Book.DoesNotExist:
            raise serializers.ValidationError("Book not found.")

        if book.copies_available < 1:
            raise serializers.ValidationError("No copies available.")

        if Loan.objects.filter(
            user=user,
            book=book,
            status='borrowed'
        ).exists():
            raise serializers.ValidationError(
                "You already borrowed this book."
            )

        data['book'] = book
        return data

    def create(self, validated_data):
        user = self.context['request'].user
        book_id = validated_data['book'].id

        with transaction.atomic():
            book = Book.objects.select_for_update().get(id=book_id)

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
