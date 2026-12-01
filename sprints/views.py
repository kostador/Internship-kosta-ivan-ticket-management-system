from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from permissions.role_permissions import IsAdminOrReadOnly
from .models import Sprint
from .serializers import SprintSerializer
from tickets.serializers import TicketSerializer

class SprintViewSet(viewsets.ModelViewSet):

    queryset = Sprint.objects.all().order_by('-id') # some ordering for consistency

    # serializer
    serializer_class = SprintSerializer

    # admins full access and employees ReadOnly access.
    permission_classes = [IsAdminOrReadOnly]

    # assign user as the creator
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    # endpoint for closing a sprint
    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):

        sprint = self.get_object()

        sprint.status = Sprint.Status.CLOSED

        sprint.save(update_fields=['status', 'updated_at'])

        serializer = self.get_serializer(sprint)

        return Response(serializer.data)


    # get the tickets in a specific sprint
    @action(detail=True, methods=['get'])
    def tickets(self, request, pk=None):
        # TODO add pagination
        sprint = self.get_object()

        tickets = sprint.tickets.all().order_by('-id')

        serializer = TicketSerializer(
            tickets,
            many=True,
        )

        return Response(serializer.data)