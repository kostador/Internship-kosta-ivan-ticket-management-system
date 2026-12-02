from rest_framework import serializers
from sprints.models import Sprint
from .models import Ticket


class TicketSerializer(serializers.ModelSerializer):

    class Meta:
        model = Ticket

        # fields to be exposed in API
        fields = [
            "id",
            "title",
            "description",
            "assignee",
            "creator",
            "estimation",
            "priority",
            "sprint",
            "created_at",
            "updated_at",
        ]

        # these fields should not be modified by clients
        read_only_fields = [
            "id",
            "creator",
            "created_at",
            "updated_at",
        ]

    # validate the sprint assignment.
    def validate_sprint(self, value):
        """
        Forbid ticket assignments to closed sprints.
        """
        # None/Null is still valid, it belongs in the backlog
        if value is None:
            return value

        # tickets can remain in their current sprints
        if self.instance and self.instance.sprint_id == value.pk:
            return value

        # The system must prevent new ticket assignments to closed sprints.
        if value.status == Sprint.Status.CLOSED:
            raise serializers.ValidationError(
                "Unable to assign a ticket to a closed sprint"
            )

        return value