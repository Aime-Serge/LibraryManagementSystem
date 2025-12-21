from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from rest_framework import status
from rest_framework.test import APITestCase
from books.models import Book
from users.models import User
from .models import Loan

class LoanAPITests(APITestCase):
    def setUp(self):
        self.student_user = User.objects.create_user(username='student', password='password', role='student', email='student@test.com')
        self.book = Book.objects.create(title='Test Book', author='Test Author', isbn='1234567890123', copies_available=1)
        self.loan = Loan.objects.create(user=self.student_user, book=self.book, status='borrowed')

    def test_renew_loan_success(self):
        """
        Ensure a user can renew an active, non-renewed loan.
        """
        self.client.force_authenticate(user=self.student_user)
        url = reverse('renew-loan', kwargs={'pk': self.loan.pk})
        
        original_due_date = self.loan.due_at
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.loan.refresh_from_db()
        self.assertTrue(self.loan.is_renewed)
        self.assertEqual(self.loan.due_at, original_due_date + timedelta(days=14))

    def test_renew_loan_already_renewed(self):
        """
        Ensure a user cannot renew a loan that has already been renewed.
        """
        # First, renew the loan successfully
        self.loan.is_renewed = True
        self.loan.save()

        self.client.force_authenticate(user=self.student_user)
        url = reverse('renew-loan', kwargs={'pk': self.loan.pk})
        
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_return_book_no_reservation(self):
        """
        Ensure returning a book increases copies_available when no reservations exist.
        """
        self.client.force_authenticate(user=self.student_user)
        url = reverse('return-book', kwargs={'pk': self.loan.pk})
        
        initial_copies = self.book.copies_available
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.book.refresh_from_db()
        self.assertEqual(self.book.copies_available, initial_copies + 1)
        
        self.loan.refresh_from_db()
        self.assertEqual(self.loan.status, 'returned')

    # More tests for reservations would go here in a real scenario,
    # but this covers the main new functionality.