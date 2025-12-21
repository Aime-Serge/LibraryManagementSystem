from django.urls import path
from .views import CreateReservationView, UserReservationListView

urlpatterns = [
    path('', UserReservationListView.as_view(), name='reservation-list'),
    path('create/', CreateReservationView.as_view(), name='create-reservation'),
]
