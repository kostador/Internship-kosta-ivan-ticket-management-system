from django_filters import rest_framework as filters
from .models import Ticket


# ticket filtering
class TicketFilter(filters.FilterSet):

    # filter by partial title
    title = filters.CharFilter(lookup_expr="icontains")

    # filter by dates
    created_at = filters.DateFromToRangeFilter()
    updated_at = filters.DateFromToRangeFilter()

    class Meta:
        model = Ticket

        fields = (
            'title',
            'priority',
            'assignee',
            'sprint',
            'created_at',
            'updated_at',
        )


# ticket filtering on specific user
class UserTicketFilter(filters.FilterSet):

    # filter by dates
    created_at = filters.DateFromToRangeFilter()
    updated_at = filters.DateFromToRangeFilter()

    class Meta:
        model = Ticket

        fields = (
            'sprint',
            'created_at',
            'updated_at',
        )

# filter tickets within a sprint
class SprintTicketFilter(filters.FilterSet):

    # filter by dates
    # TODO check which fields we want to filter by
    created_at = filters.DateFromToRangeFilter()
    updated_at = filters.DateFromToRangeFilter()

    class Meta:
        model = Ticket

        fields = (
            'priority',
            'assignee',
        )