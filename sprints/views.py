from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from permissions.role_permissions import IsAdminOrReadOnly
from .models import Sprint
from .serializers import SprintSerializer
from tickets.serializers import TicketSerializer
from tickets.filters import SprintTicketFilter
from rest_framework.exceptions import ValidationError
from django_filters.rest_framework import DjangoFilterBackend
from .filters import SprintFilter
from rest_framework.exceptions import PermissionDenied
from accounts.models import User
from drf_spectacular.utils import extend_schema
from drf_spectacular.utils import extend_schema_view

@extend_schema_view(
    list=extend_schema(
        summary="List sprints",
        description=(
            "Retrieve all active and closed sprints. "
            "Available to administrators and employees."
        )
    ),
    retrieve=extend_schema(
        summary="Retrieve a sprint",
        description=(
            "Retrieve a specific sprint by its ID. "
            "Available to administrators and employees."
        )
    ),
    create=extend_schema(
        summary="Create a sprint",
        description=(
            "Administrator only. Create a new active sprint."
        )
    ),
    update=extend_schema(
        summary="Replace a sprint",
        description=(
            "Administrator only. Update all writable sprint fields. "
        )
    ),
    partial_update=extend_schema(
        summary="Partially update a sprint",
        description=(
            "Administrator only. Update selected sprint fields. "
            "Unused fields retain their existing values."
        )
    ),
    destroy=extend_schema(
        summary="Delete a sprint",
        description=(
            "Administrator only. Delete a sprint."
        )
    )
)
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
    @extend_schema(
        summary="Close a sprint",
        description=(
                "Closes a sprint and prevents new ticket assignments. "
                "Administrator only."
        ),
        request=None,
        responses=SprintSerializer,
    )
    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):

        sprint = self.get_object()

        sprint.status = Sprint.Status.CLOSED

        sprint.save(update_fields=['status', 'updated_at'])

        serializer = self.get_serializer(sprint)

        return Response(serializer.data)


    # get the tickets in a specific sprint
    @extend_schema(
        summary="Retrieve sprint tickets",
        description=(
                "Retrieve all tickets assigned to a specific sprint. "
                "Administrators have all tickets within the specified sprint available. "
                "Employees must have at least one assigned ticket within the requested sprint. "
        ),
        responses=TicketSerializer(many=True)
    )
    @action(detail=True, methods=['get'])
    def tickets(self, request, pk=None):
        """
        Retreive tickets assigned to a specific sprint.
        Employees must have at least one assigned ticket in the sprint before accessing its tickets.

        Raises:
            PermissionDenied: Employee is not assigned to a ticket in the sprint.
            ValidationError: Invalid filtering parameters.
            Http404: Requested sprint does not exist.
        """
        sprint = self.get_object()
        # only allow employees to retreive the tickets if they are assigned a ticket in that sprint
        if request.user.role == User.Role.EMPLOYEE:
            if not sprint.tickets.filter(assignee=request.user).exists():
                raise PermissionDenied(
                    "You are not assigned to a ticket from this sprint."
                )
        tickets = sprint.tickets.all().order_by('-id')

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
            serializer = TicketSerializer(page, many=True)

            return self.get_paginated_response(serializer.data)

        serializer = TicketSerializer(
            tickets,
            many=True,
        )

        return Response(serializer.data)