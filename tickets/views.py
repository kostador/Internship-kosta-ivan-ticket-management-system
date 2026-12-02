from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from permissions.role_permissions import IsAdminOrReadOnly
from .models import Ticket
from .serializers import TicketSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from .querysets import visible_tickets
from rest_framework.generics import ListAPIView
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from accounts.models import User
from django_filters.rest_framework import DjangoFilterBackend
from .filters import TicketFilter, UserTicketFilter
from drf_spectacular.utils import extend_schema
from drf_spectacular.utils import extend_schema_view

# swagger descriptions
@extend_schema_view(
    list=extend_schema(
        summary="List tickets",
        description=(
            "Administrators can retrieve all tickets. "
            "Employees can only retrieve tickets assigned to them. "
            "Supports filtering and pagination."
        )
    ),
    retrieve=extend_schema(
        summary="Retrieve a ticket",
        description="Retrieve an accessible ticket by its ID."
    ),
    create=extend_schema(
        summary="Create a ticket",
        description=(
            "Administrator only. The creator is automatically set to the authenticated user. "
            "Tickets without a sprint (null) are considered part the backlog."
        )
    ),
    update=extend_schema(
        summary="Replace a ticket",
        description="Administrator only. Update all writable ticket fields."
    ),
    partial_update=extend_schema(
        summary="Partially update a ticket",
        description="Administrator only. Update selected ticket fields."
    ),
    destroy=extend_schema(
        summary="Delete a ticket",
        description="Administrator only. Permanently delete a ticket."
    )
)
#tickets CRUD
class TicketViewSet(ModelViewSet):

    # filtering
    filter_backends = [DjangoFilterBackend]
    filterset_class = TicketFilter

    # get tickets
    queryset = Ticket.objects.all().order_by("-id") # some ordering for consistency

    # serializer
    serializer_class = TicketSerializer

    # admins full access and employees ReadOnly access.
    permission_classes = [IsAdminOrReadOnly]

    # restrict ticket visibility based on role and authentication
    def get_queryset(self):
        return visible_tickets(
            super().get_queryset(),
            self.request.user,
        )

    # assign user as the creator.
    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)

    # get backlog ( tickets which are not assigned to a sprint )
    @extend_schema(
        summary="Retreive backlog tickets",
        description=(
                "Returns tickets not assigned to a sprint. Employees can only retreive their own tickets."
        ),
        responses=TicketSerializer(many=True),
    )
    @action(detail=False, methods=['get']) # detail = false because we dont need a sprint ID to look them up
    def backlog(self, request):
        """
        Retrieve tickets which lack an assigned sprint.

        Administrators can see all backlog tickets, while employees
        only see tickets assigned to themselves.
        """
        tickets = self.get_queryset().filter(sprint__isnull=True)

        tickets = self.filter_queryset(tickets)

        #pagination
        page = self.paginate_queryset(tickets)
        if page is not None:
            serializer = self.get_serializer(page, many=True)

            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(tickets, many=True)

        return Response(serializer.data)


class UserTicketListView(ListAPIView): # using ListAPIView since its designed for collection readonly type of endpoints
    """
    Retrieve tickets which are assigned to a specified user.

    Administrators may retrieve tickets belonging to any user.
    Employees may only retreive tickets which are assigned to themselves.
    """
    filter_backends = [DjangoFilterBackend]
    filterset_class = UserTicketFilter

    serializer_class = TicketSerializer

    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):

        user_id = self.kwargs["user_id"]

        # dont allow employees to request tickets assigned to someone else
        if self.request.user.role == User.Role.EMPLOYEE:
            if self.request.user.pk != user_id:
                raise PermissionDenied(
                    "You can only retrieve your own tickets."
                )

        # check if requested user exists
        user = get_object_or_404(User, pk=user_id)

        # retrieve assigned tickets
        tickets = Ticket.objects.filter(
            assignee=user
        ).order_by("-id")

        return visible_tickets(tickets, self.request.user)