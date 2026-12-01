from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from permissions.role_permissions import IsAdminOrReadOnly
from .models import Sprint
from .serializers import SprintSerializer
from tickets.serializers import TicketSerializer
from tickets.querysets import visible_tickets
from tickets.filters import SprintTicketFilter
from rest_framework.exceptions import ValidationError
from django_filters.rest_framework import DjangoFilterBackend
from .filters import SprintFilter
from rest_framework.exceptions import PermissionDenied
from accounts.models import User
from drf_spectacular.utils import extend_schema

class SprintViewSet(viewsets.ModelViewSet):

    queryset = Sprint.objects.all().order_by('-id') # some ordering for consistency

    # serializer
    serializer_class = SprintSerializer

    # admins full access and employees ReadOnly access.
    permission_classes = [IsAdminOrReadOnly]

    # filtering
    filter_backends = [DjangoFilterBackend]
    filterset_class = SprintFilter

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
    @extend_schema(responses=TicketSerializer(many=True))
    @action(detail=True, methods=['get'])
    def tickets(self, request, pk=None):

        sprint = self.get_object()
        # only allow employees to retreive the tickets if they are assigned a ticket in that sprint
        if request.user.role == User.Role.EMPLOYEE:
            if not sprint.tickets.filter(assignee=request.user).exists():
                raise PermissionDenied(
                    "You are not assigned to a ticket from this sprint."
                )
        tickets = sprint.tickets.all().order_by('-id')

        # TODO probably delete next line. Can employees see tickets assigned to other employees if they are in the same sprint?
        #tickets = visible_tickets(tickets, request.user) # just in case employees could bypass ticket viewing restrictions thorough the sprint api

        # filter tickets by priority and assignee.
        ticket_filter = SprintTicketFilter(
            data=request.query_params,
            queryset=tickets,
            request=request,
        )

        # input validation for filters
        if not ticket_filter.is_valid():
            raise ValidationError(ticket_filter.errors)

        tickets = ticket_filter.qs # queryset with filters applied

        #pagination
        page = self.paginate_queryset(tickets)
        if page is not None:
            serializer = self.get_serializer(page, many=True)

            return self.get_paginated_response(serializer.data)

        serializer = TicketSerializer(
            tickets,
            many=True,
        )

        return Response(serializer.data)