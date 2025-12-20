from django.test import TestCase
from .models import User

class UserCreationTest(TestCase):
    def test_create_student_user(self):
        """
        Test that a user with the 'student' role can be created.
        """
        user = User.objects.create_user(
            username='teststudent',
            password='password123',
            role='student'
        )
        self.assertEqual(user.role, 'student')

