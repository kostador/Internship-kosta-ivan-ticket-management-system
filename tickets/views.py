from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from permissions.role_permissions import IsAdminOrReadOnly
from .models import Ticket
from .serializers import TicketSerializer

# tickets CRUD
class TicketViewSet(ModelViewSet):

    # get tickets
    queryset = Ticket.objects.all().order_by("-id") # some ordering for consistency

    # serializer
    serializer_class = TicketSerializer

    # admins full access and employees ReadOnly access.
    permission_classes = [IsAdminOrReadOnly]

    # assign user as the creator.
    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)