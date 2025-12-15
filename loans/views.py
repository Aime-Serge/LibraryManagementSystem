from django.shortcuts import render

# Create your views here.
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone
from .models import Loan
from .serializers import LoanSerializer, BorrowBookSerializer
from books.models import Book


class LoanListView(generics.ListAPIView):
    serializer_class = LoanSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Loan.objects.filter(user=self.request.user)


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
        loan = Loan.objects.filter(
            id=pk,
            user=request.user,
            status='borrowed'
        ).first()

        if not loan:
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

        return Response(
            LoanSerializer(loan).data,
            status=status.HTTP_200_OK
        )
