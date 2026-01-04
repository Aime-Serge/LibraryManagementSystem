from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.reverse import reverse


@api_view(['GET'])
def api_root(request, format=None):
    return Response({
        'users': reverse('user-list', request=request, format=format),
        'books': reverse('book-list', request=request, format=format),
        'loans': reverse('loan-list', request=request, format=format),
        'reservations': reverse('reservation-list', request=request, format=format),
        'api-token-auth': reverse('api-token-auth', request=request, format=format),
    })
