from django.urls import path
from .views import LoanListView, BorrowBookView, ReturnBookView

urlpatterns = [
    path('', LoanListView.as_view(), name='loan-list'),
    path('borrow/', BorrowBookView.as_view(), name='borrow-book'),
    path('<int:pk>/return/', ReturnBookView.as_view(), name='return-book'),
]
