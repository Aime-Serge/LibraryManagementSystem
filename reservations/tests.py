from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from books.models import Book
from users.models import User
from loans.models import Loan
from .models import Reservation

class ReservationAPITests(APITestCase):
    def setUp(self):
        self.student_user = User.objects.create_user(username='student', password='password', role='student', email='student@test.com')
        self.another_user = User.objects.create_user(username='another', password='password', role='student', email='another@test.com')
        self.book = Book.objects.create(title='Reserved Book', author='Test Author', isbn='1111111111111', copies_available=0)

    def test_create_reservation_unavailable_book(self):
        """
        Ensure a user can create a reservation for an unavailable book.
        """
        self.client.force_authenticate(user=self.student_user)
        url = reverse('create-reservation')
        data = {'book_id': self.book.id}
        
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Reservation.objects.count(), 1)
        self.assertEqual(Reservation.objects.first().user, self.student_user)
        self.assertEqual(Reservation.objects.first().status, 'pending')

    def test_create_reservation_available_book(self):
        """
        Ensure a user cannot create a reservation for an available book.
        """
        self.book.copies_available = 1
        self.book.save()

        self.client.force_authenticate(user=self.student_user)
        url = reverse('create-reservation')
        data = {'book_id': self.book.id}
        
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Reservation.objects.count(), 0)

    def test_return_book_fulfills_reservation(self):
        """
        Ensure returning a book fulfills the oldest pending reservation.
        """
        # First, another user borrows the book and a reservation is made
        loan = Loan.objects.create(user=self.another_user, book=self.book, status='borrowed')
        reservation = Reservation.objects.create(user=self.student_user, book=self.book, status='pending')

        # The other user returns the book
        self.client.force_authenticate(user=self.another_user)
        url = reverse('return-book', kwargs={'pk': loan.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check that the reservation is fulfilled and copies are still 0
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, 'fulfilled')
        
        self.book.refresh_from_db()
        self.assertEqual(self.book.copies_available, 0) # The copy is held for the reservation

    def test_borrow_with_fulfilled_reservation(self):
        """
        Ensure a user can borrow a book if they have a fulfilled reservation.
        """
        # Create a fulfilled reservation for the user
        Reservation.objects.create(user=self.student_user, book=self.book, status='fulfilled')
        
        self.client.force_authenticate(user=self.student_user)
        url = reverse('borrow-book')
        data = {'book_id': self.book.id}

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Ensure a loan was created
        self.assertEqual(Loan.objects.count(), 1)
        loan = Loan.objects.first()
        self.assertEqual(loan.user, self.student_user)
        self.assertEqual(loan.book, self.book)

        # Ensure the reservation is now completed
        reservation = Reservation.objects.get(user=self.student_user, book=self.book)
        self.assertEqual(reservation.status, 'completed')