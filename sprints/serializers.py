from rest_framework import serializers
from .models import Sprint


class SprintSerializer(serializers.ModelSerializer):

    class Meta:
        model = Sprint

        # fields to be exposed in API
        fields = (
            'id',
            'name',
            'description',
            'start_date',
            'end_date',
            'status',
            'created_by',
            'created_at',
            'updated_at',
        )

        # these fields should not be modified by clients
        read_only_fields = (
            'id',
            'status', # we use a dedicated endpoint for closing sprints
            'created_by',
            'created_at',
            'updated_at',
        )

    # validations
    def validate(self, attrs):
        """
        Ensure the sprint end date is not earlier than its start date.

        Raises:
            ValidationError: End date cannot be earlier than start date.
        """
        start_date = attrs.get(
            'start_date',
            getattr(self.instance, 'start_date', None)
        )

        end_date = attrs.get(
            'end_date',
            getattr(self.instance, 'end_date', None)
        )

        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError({
                'end_date': 'End date cannot be earlier than start date.'
            })

        return attrs