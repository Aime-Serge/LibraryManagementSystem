from rest_framework import serializers
from django.utils import timezone
from datetime import timedelta
from .models import Loan
from books.models import Book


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
            'due_date',
            'returned_at',
            'status',
        ]
        read_only_fields = [
            'id',
            'borrowed_at',
            'returned_at',
            'status',
        ]


class BorrowBookSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()

    def validate(self, data):
        user = self.context['request'].user
        book = Book.objects.filter(id=data['book_id']).first()

        if not book:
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
        book = validated_data['book']

        book.copies_available -= 1
        book.save()

        loan = Loan.objects.create(
            user=user,
            book=book,
            due_date=timezone.now() + timedelta(days=14),
        )
        return loan
