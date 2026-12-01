from django_filters import rest_framework as filters
from .models import Sprint


class SprintFilter(filters.FilterSet):

    # filter by partial name
    name = filters.CharFilter(lookup_expr="icontains")

    # filter by dates
    start_date = filters.DateFromToRangeFilter()
    end_date = filters.DateFromToRangeFilter()

    class Meta:
        model = Sprint

        fields = (
            "name",
            "status",
            "start_date",
            "end_date",
            "created_by",
        )