from django.utils import timezone
from django.core.mail import send_mail
from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.permissions import IsAdminUser, IsLibrarianUser
from books.models import Book
from .models import Loan
from .serializers import BorrowBookSerializer, LoanSerializer


class LoanListView(generics.ListAPIView):
    serializer_class = LoanSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Loan.objects.filter(user=self.request.user)


class OverdueLoanListView(generics.ListAPIView):
    serializer_class = LoanSerializer
    permission_classes = [permissions.IsAuthenticated, (IsAdminUser | IsLibrarianUser)]

    def get_queryset(self):
        return Loan.objects.filter(due_at__lt=timezone.now(), status='borrowed')


class BorrowBookView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = BorrowBookSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        loan = serializer.save()

        return Response(
            LoanSerializer(loan).data,
            status=status.HTTP_201_CREATED
        )


class ReturnBookView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        with transaction.atomic():
            try:
                loan = Loan.objects.select_for_update().get(
                    id=pk,
                    user=request.user,
                    status='borrowed'
                )
            except Loan.DoesNotExist:
                return Response(
                    {"detail": "Active loan not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            loan.status = 'returned'
            loan.returned_at = timezone.now()
            loan.save()

            book = loan.book
            book.copies_available += 1
            book.save()

        # Send confirmation email
        send_mail(
            'Book Returned Successfully',
            f'Hi {loan.user.username},\n\n'
            f'You have successfully returned the book "{book.title}".\n'
            f'Return Date: {loan.returned_at.strftime("%Y-%m-%d %H:%M")}\n\n'
            'Thank you for using the Library Management System.',
            'no-reply@librarysystem.com',
            [loan.user.email],
            fail_silently=False,
        )

        return Response(
            LoanSerializer(loan).data,
            status=status.HTTP_200_OK
        )
