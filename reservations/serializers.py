from django.utils import timezone
from rest_framework import serializers
from books.models import Book
from .models import Reservation

class ReservationSerializer(serializers.ModelSerializer):
    book_title = serializers.ReadOnlyField(source='book.title')
    user_username = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Reservation
        fields = [
            'id',
            'user',
            'user_username',
            'book',
            'book_title',
            'created_at',
            'status',
            'fulfilled_at',
            'cancelled_at',
        ]
        read_only_fields = [
            'id',
            'user',
            'user_username',
            'created_at',
            'status',
            'fulfilled_at',
            'cancelled_at',
        ]


class CreateReservationSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()

    def validate(self, data):
        user = self.context['request'].user
        book_id = data['book_id']

        try:
            book = Book.objects.get(id=book_id)
        except Book.DoesNotExist:
            raise serializers.ValidationError("Book not found.")

        if book.copies_available > 0:
            raise serializers.ValidationError("Cannot reserve a book that is currently available.")

        if Reservation.objects.filter(user=user, book=book, status='pending').exists():
            raise serializers.ValidationError("You already have a pending reservation for this book.")

        data['book'] = book
        return data

    def create(self, validated_data):
        user = self.context['request'].user
        book = validated_data['book']

        reservation = Reservation.objects.create(
            user=user,
            book=book,
        )
        return reservation
