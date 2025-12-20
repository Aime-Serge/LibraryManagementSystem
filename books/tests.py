from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from books.models import Book
from users.models import User


class BookTests(APITestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(username='admin', password='password', role='admin')
        self.librarian_user = User.objects.create_user(username='librarian', password='password', role='librarian')
        self.student_user = User.objects.create_user(username='student', password='password', role='student')
        self.book = Book.objects.create(title='Test Book', author='Test Author', isbn='1234567890123', copies_available=1)
        self.client = APIClient()

    def test_get_book_list_authenticated(self):
        self.client.force_authenticate(user=self.student_user)
        url = reverse('book-list-create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_book_list_unauthenticated(self):
        url = reverse('book-list-create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_book_admin(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('book-list-create')
        data = {'title': 'New Book', 'author': 'New Author', 'isbn': '9876543210987', 'copies_available': 5}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_book_librarian(self):
        self.client.force_authenticate(user=self.librarian_user)
        url = reverse('book-list-create')
        data = {'title': 'Another New Book', 'author': 'Another New Author', 'isbn': '9876543210988', 'copies_available': 3}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_book_student(self):
        self.client.force_authenticate(user=self.student_user)
        url = reverse('book-list-create')
        data = {'title': 'Unauthorized Book', 'author': 'Unauthorized Author', 'isbn': '9876543210989', 'copies_available': 1}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_book_admin(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('book-detail', kwargs={'pk': self.book.pk})
        data = {'title': 'Updated Title'}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_book_admin(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('book-detail', kwargs={'pk': self.book.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)