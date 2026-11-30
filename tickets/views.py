from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from permissions.role_permissions import IsAdminOrReadOnly
from .models import Ticket
from .serializers import TicketSerializer
from rest_framework.decorators import action
from rest_framework.response import Response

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

    # get backlog ( tickets which are not assigned to a sprint )
    @action(detail=False, methods=['get']) # detail = false because we dont need a sprint ID to look them up
    def backlog(self, request):

        tickets = self.get_queryset().filter(sprint__isnull=True)

        serializer = self.get_serializer(tickets, many=True)

        return Response(serializer.data)