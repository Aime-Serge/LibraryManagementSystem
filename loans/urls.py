from django.urls import path
from .views import (
    LoanListView,
    BorrowBookView,
    ReturnBookView,
    OverdueLoanListView,
    RenewLoanView
)

urlpatterns = [
    path('', LoanListView.as_view(), name='loan-list'),
    path('overdue/', OverdueLoanListView.as_view(), name='overdue-loan-list'),
    path('borrow/', BorrowBookView.as_view(), name='borrow-book'),
    path('<int:pk>/return/', ReturnBookView.as_view(), name='return-book'),
    path('<int:pk>/renew/', RenewLoanView.as_view(), name='renew-loan'),
]
