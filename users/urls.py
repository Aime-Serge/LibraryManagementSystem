from django.urls import path
from .views import UserListCreateView, UserDetailView, LogoutView, MeView

urlpatterns = [
    path('', UserListCreateView.as_view(), name='user-list-create'),
    path('me/', MeView.as_view(), name='user-me'),
    path('<int:pk>/', UserDetailView.as_view(), name='user-detail'),
    path('logout/', LogoutView.as_view(), name='user-logout'),
]
